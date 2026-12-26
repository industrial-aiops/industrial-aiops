"""Evaluation contract tests use synthetic rows, never substitute for TEP execution."""

from copy import deepcopy
from datetime import UTC, datetime, timedelta

import pytest

from iaiops.core.evaluation.drift import evaluate


def dataset():
    def rows(values, day):
        return [
            {
                "ts": (datetime(2026, 1, day, tzinfo=UTC) + timedelta(seconds=i * 900)).isoformat(),
                "elapsed_s": i * 900,
                "quality": "good",
                "value": v,
            }
            for i, v in enumerate(values)
        ]

    return {
        "schema": "iaiops.drift-dataset/v1",
        "policy": {
            "revision": "synthetic-v1",
            "unit": "declared units",
            "condition": "synthetic",
            "tag": "value",
            "max_gap_s": 901,
            "stride_samples": 10,
        },
        "reference": {"source_group": "training", "samples": rows([-1, 1] * 60, 1)},
        "cases": [
            {
                "id": "fault",
                "source_group": "heldout-fault",
                "unit": "declared units",
                "condition": "synthetic",
                "samples": rows([0] * 40 + [i * 0.05 for i in range(80)], 3),
                "label": {"event": True, "by": "synthetic fixture", "onset_elapsed_s": 40 * 900},
            },
            {
                "id": "normal",
                "source_group": "heldout-normal",
                "unit": "declared units",
                "condition": "synthetic",
                "samples": rows([-1, 1] * 60, 3),
                "label": {"event": False, "by": "synthetic fixture", "onset_elapsed_s": None},
            },
        ],
    }


def test_reproducible_detection_delay_and_refusal_coverage():
    data = dataset()
    before = deepcopy(data)
    r = evaluate(data)
    assert r == evaluate(data) and data == before
    assert r["metrics"]["event_recall"] == 1
    assert r["metrics"]["false_alert_episodes"] == 0
    assert r["metrics"]["abstained"] > 0
    assert r["metrics"]["detection_delays_s"][0] >= 0
    assert r["metrics"]["physical_predictive_lead_s"] is None


def test_labels_do_not_change_detector_outputs():
    data = dataset()
    first = evaluate(data)
    data["cases"][0]["label"] = {
        "event": False,
        "by": "different declared label",
        "onset_elapsed_s": None,
    }
    second = evaluate(data)
    assert first["cases"][0]["assessments"] == second["cases"][0]["assessments"]


def test_abstained_events_are_still_missed():
    data = dataset()
    for row in data["cases"][0]["samples"]:
        row["quality"] = "bad"
    r = evaluate(data)
    assert r["metrics"]["event_recall"] == 0
    assert r["metrics"]["detection_delays_s"] == []


@pytest.mark.parametrize("failure", ["leak", "clock", "unknown-policy", "onset"])
def test_invalid_contract_refuses(failure):
    data = dataset()
    if failure == "leak":
        data["cases"][0]["source_group"] = "training"
    elif failure == "clock":
        data["cases"][0]["samples"][-1]["elapsed_s"] = 1
    elif failure == "unknown-policy":
        data["policy"]["secret_tuned_threshold"] = 99
    else:
        data["cases"][0]["label"]["onset_elapsed_s"] = 99999999
    with pytest.raises(ValueError):
        evaluate(data)


@pytest.mark.parametrize("field", ["tag", "max_gap_s", "reference-samples", "duplicate-id"])
def test_missing_required_fields_are_contract_errors(field):
    data = dataset()
    if field == "reference-samples":
        del data["reference"]["samples"]
    elif field == "duplicate-id":
        data["cases"][1]["id"] = data["cases"][0]["id"]
    else:
        del data["policy"][field]
    with pytest.raises(ValueError):
        evaluate(data)


def test_cli_bundle_replays_and_rejects_tampering_and_audit_failure(tmp_path, monkeypatch):
    import json
    import zipfile

    from typer.testing import CliRunner

    from iaiops.cli.baseline import baseline_app
    from iaiops.core.evaluation.drift import read_bundle
    from iaiops.core.governance import audit

    class Audit:
        def log(self, **event):
            return True

        def query(self, **query):
            return []

    monkeypatch.setattr(audit, "get_engine", lambda: Audit())
    source, out = tmp_path / "input.json", tmp_path / "result.zip"
    source.write_text(json.dumps(dataset()))
    runner = CliRunner()
    args = ["drift-evaluate", "--input", str(source), "--out", str(out)]
    result = runner.invoke(baseline_app, args)
    assert result.exit_code == 0, result.output
    assert read_bundle(out) == evaluate(dataset())
    replay = runner.invoke(baseline_app, ["drift-replay", "--bundle", str(out)])
    assert replay.exit_code == 0, replay.output
    assert json.loads(result.stdout) == json.loads(replay.stdout)
    assert out.stat().st_mode & 0o777 == 0o600
    before = out.read_bytes()
    assert runner.invoke(baseline_app, args).exit_code != 0
    assert out.read_bytes() == before
    with zipfile.ZipFile(out) as z:
        entries = {n: z.read(n) for n in z.namelist()}
    entries["evaluation.json"] = b"{}"
    altered = tmp_path / "altered.zip"
    with zipfile.ZipFile(altered, "w") as z:
        for name, raw in entries.items():
            z.writestr(name, raw)
    with pytest.raises(ValueError, match="hash mismatch"):
        read_bundle(altered)
    monkeypatch.setattr(Audit, "log", lambda self, **event: False)
    failed = tmp_path / "failed.zip"
    args[-1] = str(failed)
    assert runner.invoke(baseline_app, args).exit_code == 1
    assert not failed.exists()


def test_fault_active_before_onset_is_not_credited(monkeypatch):
    from iaiops.core.evaluation import drift

    monkeypatch.setattr(drift, "slow_drift", lambda *a, **kw: {"status": "drift", "signal": {}})
    r = evaluate(dataset())["metrics"]
    assert r["false_alert_episodes"] == 2
    assert r["event_recall"] == 0


def test_converter_checksum_verifies_real_bytes(tmp_path):
    import hashlib
    import importlib.util
    from pathlib import Path

    path = Path(__file__).parents[1] / "demo/process-drift/tep/prepare.py"
    spec = importlib.util.spec_from_file_location("tep_prepare", path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    file = tmp_path / "fixture"
    file.write_bytes(b"synthetic bytes, not RData")
    md5 = hashlib.md5(file.read_bytes(), usedforsecurity=False).hexdigest()
    assert module.file_receipt(file, md5)["sha256"] == hashlib.sha256(file.read_bytes()).hexdigest()
    with pytest.raises(ValueError, match="checksum"):
        module.file_receipt(file, "0" * 32)
