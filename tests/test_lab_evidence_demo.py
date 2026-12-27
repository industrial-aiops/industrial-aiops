"""Synthetic lab-demo acceptance; no instrument, method-validation or customer claim."""

import json
import runpy
import subprocess
import sys
import zipfile
from copy import deepcopy
from pathlib import Path
from types import SimpleNamespace

import pytest

from iaiops.core.governance.audit import AuditEngine

ROOT = Path(__file__).parents[1]
DEMO = ROOT / "demo/lab-evidence"
API = runpy.run_path(str(DEMO / "evidence_demo.py"))
assess, render, export, replay = (API[k] for k in ["assess", "render", "export_bundle", "replay"])


@pytest.fixture
def data():
    return json.loads((DEMO / "fixture.json").read_text())


def test_all_attempts_retained_and_labels_never_grant_release(data):
    before = deepcopy(data)
    report = assess(data)
    assert report == assess(data) and data == before
    assert report["attempts_total"] == 8
    rows = {r["run_id"]: r for r in report["runs"]}
    assert rows["negative"]["technical_status"] == "COMPLETE"
    assert rows["negative"]["scientific_outcome"] == "negative"
    assert rows["missing"]["technical_status"] == "GAPS"
    assert rows["missing"]["scientific_outcome"] == "not_measured"
    assert rows["stale"]["gaps"] == ["snapshot_stale"]
    assert rows["context"]["context_associations"][0]["relationship"] == "time_overlap_only"
    assert rows["unknown"]["technical_status"] == "INDETERMINATE"
    assert rows["qc-rejected"]["technical_status"] == "REVIEW_REQUIRED"
    assert rows["retry"]["retest_of"] == "missing"
    assert rows["retry"]["method_revision"] == "method-v2"
    assert rows["missing"]["method_revision"] == "method-v1"
    for row in report["runs"]:
        assert row["human_review"] == "PENDING"
        assert row["release_approval"] == row["training_authorization"] == "NOT_GRANTED"


@pytest.mark.parametrize(
    "change,reason",
    [
        ("content", "hash_mismatch"),
        ("run_id", "identity_mismatch"),
        ("sample_id", "identity_mismatch"),
        ("method_revision", "method_revision_mismatch"),
    ],
)
def test_attachment_evidence_cannot_silently_change(data, change, reason):
    data["runs"][0]["attachments"][0][change] = "changed"
    row = assess(data)["runs"][0]
    assert row["technical_status"] == "GAPS"
    assert any(reason in g for g in row["gaps"])


def test_empty_attachment_is_not_complete(data):
    entry = data["runs"][0]["attachments"][0]
    entry.update(content="", sha256=API["digest"](b""))
    assert "raw_curve:empty" in assess(data)["runs"][0]["gaps"]


def test_unknown_clock_does_not_assert_event_overlap(data):
    row = data["runs"][4]
    row["clock_verified"] = False
    result = assess(data)["runs"][4]
    assert result["technical_status"] == "INDETERMINATE"
    assert result["context_associations"][0]["relationship"] == "unknown_clock_basis"
    assert "context_event_overlap" not in result["review_reasons"]


@pytest.mark.parametrize(
    "mutation",
    [
        "real",
        "duplicate-run",
        "duplicate-kind",
        "bad-kind",
        "retry-missing",
        "retry-sample",
        "retry-forward",
        "naive-clock",
        "bad-window",
        "qc",
        "outcome",
        "policy",
    ],
)
def test_unsupported_declarations_refuse(data, mutation):
    if mutation == "real":
        data["synthetic"] = False
    elif mutation == "duplicate-run":
        data["runs"].append(deepcopy(data["runs"][0]))
    elif mutation == "duplicate-kind":
        data["runs"][0]["attachments"][1] = deepcopy(data["runs"][0]["attachments"][0])
    elif mutation == "bad-kind":
        data["runs"][0]["attachments"][0]["kind"] = "arbitrary-file"
    elif mutation == "retry-missing":
        data["runs"][-2]["retest_of"] = "absent"
    elif mutation == "retry-sample":
        data["runs"][-2]["retest_of"] = "normal"
    elif mutation == "retry-forward":
        data["runs"][0]["retest_of"] = "retry"
    elif mutation == "naive-clock":
        data["runs"][0]["start"] = "2026-12-01T10:00:00"
    elif mutation == "bad-window":
        data["runs"][0]["end"] = data["runs"][0]["start"]
    elif mutation == "qc":
        data["runs"][0]["method_qc"] = "AI-approved"
    elif mutation == "outcome":
        data["runs"][0]["scientific_outcome"] = "healthy"
    elif mutation == "policy":
        data["max_snapshot_age_s"] = True
    with pytest.raises(ValueError):
        assess(data)


def test_html_is_inert_and_deterministic(data):
    data["runs"][0]["sample_id"] = '<script>alert("x")</script>'
    result = assess(data)
    page = render(result)
    assert page == render(result)
    assert b"<script>" not in page and b"&lt;script&gt;" in page
    assert b"default-src 'none'" in page
    assert b"NOT_GRANTED" not in page  # only pending reviewer status shown


def test_audit_failure_exports_nothing(data, tmp_path):
    out = tmp_path / "failed.zip"
    with pytest.raises(ValueError, match="audit failed"):
        export(out, data, SimpleNamespace(log=lambda **kw: False))
    assert not out.exists()


def test_round_trip_audit_and_exclusive_output(data, tmp_path):
    engine = AuditEngine(tmp_path / "audit.db")
    out = tmp_path / "bundle.zip"
    export(out, data, engine)
    assert replay(out) == assess(data)
    assert engine.verify_chain()["ok"]
    assert engine.query()[0]["origin"] == "cli"
    saved = out.read_bytes()
    with pytest.raises(ValueError, match="new bundle path"):
        export(out, data, engine)
    assert out.read_bytes() == saved
    assert len(engine.query()) == 1
    assert out.stat().st_mode & 0o777 == 0o600


def rewrite(path, mutate):
    with zipfile.ZipFile(path) as archive:
        entries = {n: archive.read(n) for n in archive.namelist()}
    mutate(entries)
    with zipfile.ZipFile(path, "w", compression=zipfile.ZIP_DEFLATED) as archive:
        for name, raw in entries.items():
            archive.writestr(name, raw)


@pytest.mark.parametrize(
    "target", ["input.json", "results.json", "report.html", "audit-reference.json"]
)
def test_tampered_bytes_refused(data, tmp_path, target):
    out = tmp_path / "bundle.zip"
    export(out, data, AuditEngine(tmp_path / "audit.db"))
    rewrite(out, lambda entries: entries.__setitem__(target, b"changed"))
    with pytest.raises(ValueError, match="hash mismatch"):
        replay(out)


def test_recomputed_inventory_cannot_hide_nonreproducing_report(data, tmp_path):
    out = tmp_path / "bundle.zip"
    export(out, data, AuditEngine(tmp_path / "audit.db"))

    def mutate(entries):
        entries["report.html"] = b"forged approval"
        manifest = json.loads(entries["manifest.json"])
        manifest["files"]["report.html"] = {
            "sha256": API["digest"](entries["report.html"]),
            "bytes": len(entries["report.html"]),
        }
        entries["manifest.json"] = json.dumps(manifest).encode()

    rewrite(out, mutate)
    with pytest.raises(ValueError, match="does not reproduce"):
        replay(out)


@pytest.mark.parametrize("issue", ["duplicate", "extra", "expanded-size", "source", "inventory"])
def test_archive_boundaries(data, tmp_path, issue):
    out = tmp_path / "bundle.zip"
    export(out, data, AuditEngine(tmp_path / "audit.db"))
    if issue == "duplicate":
        with pytest.warns(UserWarning, match="Duplicate name"):
            with zipfile.ZipFile(out, "a") as archive:
                archive.writestr("input.json", b"duplicate")
    else:

        def mutate(entries):
            if issue == "extra":
                entries["../../outside"] = b"no extraction"
            elif issue == "expanded-size":
                entries["input.json"] = b" " * (API["LIMIT"] + 1)
            else:
                manifest = json.loads(entries["manifest.json"])
                if issue == "source":
                    manifest["evaluator_sha256"] = "0" * 64
                else:
                    manifest["files"].pop("input.json")
                entries["manifest.json"] = json.dumps(manifest).encode()

        rewrite(out, mutate)
    with pytest.raises(ValueError):
        replay(out)


def test_operator_demo_and_replay_without_user_home_state(tmp_path):
    out = tmp_path / "new-demo"
    cmd = [sys.executable, str(DEMO / "run_demo.py")]
    process = subprocess.run(
        [*cmd, "--out-dir", str(out)], capture_output=True, text=True, timeout=30
    )
    assert process.returncode == 0, process.stderr
    result = json.loads(process.stdout)
    assert result["attempts"] == 8 and result["audit_chain"]["ok"]
    assert result["real_customer_validation"] == "NOT RUN"
    repeated = subprocess.run(
        [*cmd, "--out-dir", str(out)], capture_output=True, text=True, timeout=30
    )
    assert repeated.returncode != 0
    replayed = subprocess.run(
        [*cmd, "--replay", str(out / "evidence.zip")], capture_output=True, text=True, timeout=30
    )
    assert replayed.returncode == 0, replayed.stderr


@pytest.mark.parametrize("kind", ["result_export", "method_record", "qc_record"])
def test_rehashed_but_conflicting_attachment_fields_still_gap(data, kind):
    entry = next(e for e in data["runs"][0]["attachments"] if e["kind"] == kind)
    value = json.loads(entry["content"])
    value["sample_id"] = "another-sample"
    entry["content"] = json.dumps(value)
    entry["sha256"] = API["digest"](entry["content"].encode())
    assert f"{kind}:content_declaration_mismatch" in assess(data)["runs"][0]["gaps"]


def test_nonfinite_trace_is_not_declared_complete(data):
    entry = data["runs"][0]["attachments"][0]
    entry["content"] = "elapsed_s,signal_au\n0,nan\n"
    entry["sha256"] = API["digest"](entry["content"].encode())
    assert "raw_curve:unreadable_fixture_content" in assess(data)["runs"][0]["gaps"]
