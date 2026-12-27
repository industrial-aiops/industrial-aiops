"""Contract boundary checks on synthetic records; no scientific acceptance claim."""

import hashlib
import json
import runpy
from copy import deepcopy
from pathlib import Path
from types import SimpleNamespace

import pytest

from iaiops.core.evaluation.lab_evidence import (
    ContractError,
    assess,
    contract,
    loads,
    validate_fixture,
)

ROOT = Path(__file__).parents[1]
FIXTURES = ROOT / "tests/fixtures/lab_evidence"
DEMO = ROOT / "demo/lab-evidence"
API = runpy.run_path(str(DEMO / "evidence_demo.py"))


@pytest.fixture
def data():
    return json.loads((DEMO / "fixture.json").read_text())


def content(entry, value):
    entry["content"] = value
    entry["sha256"] = hashlib.sha256(value.encode()).hexdigest()


def test_committed_golden_result_and_purity(data):
    before = deepcopy(data)
    assert assess(data) == json.loads((FIXTURES / "expected.json").read_text())
    assert data == before


@pytest.mark.parametrize(
    "case", json.loads((FIXTURES / "failures.json").read_text()), ids=lambda c: c["name"]
)
def test_failure_fixtures_are_structured_and_do_not_leak_values(data, case):
    current = data
    for part in case["path"][:-1]:
        current = current[part]
    if case.get("remove"):
        del current[case["path"][-1]]
    else:
        current[case["path"][-1]] = case["value"]
    with pytest.raises(ContractError) as error:
        assess(data)
    assert error.value.as_dict() == {
        "schema": "iaiops.lab-contract-error/v1",
        "code": case["code"],
        "path": case["error_path"],
    }
    assert str(error.value) == f"{case['code']} at {case['error_path']}"


@pytest.mark.parametrize("value", [None, [], "", 1, True])
def test_nonobject_top_level_has_a_contract_error(value):
    with pytest.raises(ContractError, match=r"expected_object at \$"):
        assess(value)


@pytest.mark.parametrize(
    "raw,code",
    [
        ('{"a":1,"a":2}', "duplicate_json_key"),
        ('{"a":{"b":1,"b":2}}', "duplicate_json_key"),
        ('{"a":NaN}', "nonfinite_json_number"),
        ('{"a":1e999}', "nonfinite_json_number"),
        ("[Infinity]", "nonfinite_json_number"),
        ("[1,]", "invalid_json"),
        (b"\xff", "invalid_utf8"),
        ("[" * 17 + "0" + "]" * 17, "json_depth_limit"),
    ],
)
def test_strict_json_before_assessment(raw, code):
    with pytest.raises(ContractError) as error:
        loads(raw)
    assert (error.value.code, error.value.path) == (code, "$")


def test_json_depth_scanner_ignores_escaped_strings_and_accepts_boundary():
    assert loads("[" * 16 + "0" + "]" * 16)
    assert loads(json.dumps({"x": '[{\\"' * 30})) == {"x": '[{\\"' * 30}


@pytest.mark.parametrize(
    "timestamp",
    [
        None,
        0,
        [],
        "2026-12-01 10:00:00Z",
        "2026-02-30T10:00:00Z",
        "2026-12-01T10:00:00+12:99",
        "2026-12-01T10:00:00-00:00",
    ],
)
def test_invalid_clocks_have_field_paths(data, timestamp):
    data["runs"][0]["start"] = timestamp
    with pytest.raises(ContractError) as error:
        assess(data)
    assert (error.value.code, error.value.path) == ("invalid_timestamp", "$.runs[0].start")


def test_offset_normalization_and_half_open_event_windows(data):
    run = data["runs"][0]
    run["start"] = "2026-12-01T12:00:00+02:00"
    run["context_events"] = [
        {
            "id": "touch",
            "observation": "Synthetic boundary event",
            "start": run["end"],
            "end": "2026-12-01T10:11:00Z",
        }
    ]
    assert assess(data)["runs"][0]["technical_status"] == "COMPLETE"
    assert assess(data)["runs"][0]["context_associations"] == []
    run["context_events"][0]["start"] = "2026-12-01T10:09:59Z"
    assert assess(data)["runs"][0]["technical_status"] == "REVIEW_REQUIRED"


@pytest.mark.parametrize("which", ["qc", "clock", "future"])
def test_unknown_does_not_hide_gaps_or_invent_scientific_result(data, which):
    run = data["runs"][0]
    run["attachments"] = []
    if which == "qc":
        run["method_qc"] = "not_provided"
    elif which == "clock":
        run["clock_verified"] = False
    else:
        run["snapshot_at"] = "2026-12-01T10:11:00Z"
    row = assess(data)["runs"][0]
    assert row["technical_status"] == "INDETERMINATE"
    assert len(row["gaps"]) == 4 and row["unknown"]
    assert row["scientific_outcome"] == "positive"
    assert row["release_approval"] == row["training_authorization"] == "NOT_GRANTED"


def test_freshness_uses_run_end_and_accepts_policy_boundary(data):
    data["runs"][0]["snapshot_at"] = "2026-12-01T10:09:00Z"
    assert assess(data)["runs"][0]["technical_status"] == "COMPLETE"
    data["runs"][0]["snapshot_at"] = "2026-12-01T10:08:59Z"
    assert "snapshot_stale" in assess(data)["runs"][0]["gaps"]


def test_retry_preserves_all_attempts_but_rejects_time_inversion(data):
    # A method/instrument change is a declaration, not inferred equivalence.
    data["runs"][6]["instrument_id"] = "synthetic-instrument-v2"
    assert assess(data)["runs"][6]["instrument_id"] == "synthetic-instrument-v2"
    data["runs"][6]["start"] = data["runs"][2]["start"]
    with pytest.raises(ContractError) as error:
        assess(data)
    assert error.value.code == "retry_time_order"


@pytest.mark.parametrize("count,valid", [(10_000, True), (10_001, False)])
def test_trace_row_boundary(data, count, valid):
    content(
        data["runs"][0]["attachments"][0],
        "elapsed_s,signal_au\n" + "".join(f"{i},0\n" for i in range(count)),
    )
    if valid:
        assert assess(data)["runs"][0]["technical_status"] == "COMPLETE"
    else:
        with pytest.raises(ContractError) as error:
            assess(data)
        assert error.value.code == "trace_rows_limit"


@pytest.mark.parametrize("length,valid", [(262_144, True), (262_145, False)])
def test_utf8_attachment_byte_boundary(data, length, valid):
    entry = data["runs"][0]["attachments"][1]
    content(entry, "é" * (length // 2) + ("x" if length % 2 else ""))
    if valid:
        validate_fixture(data)  # Bad JSON is a gap; it remains a structurally bounded attachment.
        assert "result_export:unreadable_fixture_content" in assess(data)["runs"][0]["gaps"]
    else:
        with pytest.raises(ContractError) as error:
            validate_fixture(data)
        assert error.value.code == "attachment_bytes_limit"


@pytest.mark.parametrize("field,count", [("runs", 101), ("attachments", 5), ("context_events", 21)])
def test_collection_limits(data, field, count):
    if field == "runs":
        data["runs"] = [deepcopy(data["runs"][0])] * count
    else:
        item = data["runs"][4] if field == "context_events" else data["runs"][0]
        item[field] = [deepcopy(item[field][0])] * count
    with pytest.raises(ContractError) as error:
        validate_fixture(data)
    assert error.value.code == "list_limit"


def test_duplicate_event_id_is_ambiguous(data):
    events = data["runs"][4]["context_events"]
    events.append(deepcopy(events[0]))
    with pytest.raises(ContractError) as error:
        assess(data)
    assert error.value.code == "duplicate_event"


def test_aggregate_content_limit_precedes_assessment(data):
    run = deepcopy(data["runs"][0])
    for entry in run["attachments"]:
        content(entry, "x" * contract.MAX_ATTACHMENT_BYTES)
    data["runs"] = [deepcopy(run) for _ in range(4)]
    for i, item in enumerate(data["runs"]):
        item["run_id"] = f"bounded-{i}"
    with pytest.raises(ContractError) as error:
        assess(data)
    assert error.value.code == "total_content_limit"


def test_total_input_byte_limit_and_escaped_serialization(data, monkeypatch):
    with pytest.raises(ContractError, match="input_too_large"):
        loads(b" " * (contract.LIMIT + 1))
    # A reduced limit exercises canonical escaped-byte accounting without an 8 MB fixture.
    data["declared_by"] = "\x00" * 500
    size = len(json.dumps(data, ensure_ascii=False, sort_keys=True, indent=2).encode())
    monkeypatch.setattr(contract, "LIMIT", size - 1)
    with pytest.raises(ContractError, match="input_too_large"):
        validate_fixture(data)
    monkeypatch.setattr(contract, "LIMIT", size)
    validate_fixture(data)


@pytest.mark.parametrize(
    "raw",
    [
        "elapsed_s,signal_au\n-1,2\n",
        "elapsed_s,signal_au\n0,1,ignored\n",
        "elapsed_s,signal_au\n0,1\n0,2\n",
        "elapsed_s,signal_au\n0,inf\n",
        'elapsed_s,signal_au\n0,"broken\n',
    ],
)
def test_invalid_traces_are_gaps(data, raw):
    content(data["runs"][0]["attachments"][0], raw)
    assert "raw_curve:unreadable_fixture_content" in assess(data)["runs"][0]["gaps"]


@pytest.mark.parametrize("mutation", ["duplicate-key", "depth", "unknown-field", "bool-is-not-int"])
def test_inner_json_cannot_look_complete_with_unsupported_content(data, mutation):
    entry = data["runs"][0]["attachments"][1]
    doc = json.loads(entry["content"])
    if mutation == "duplicate-key":
        raw = entry["content"].rstrip()[:-1] + ', "synthetic":true}'
    elif mutation == "depth":
        raw = "[" * 17 + "0" + "]" * 17
    else:
        doc["url" if mutation == "unknown-field" else "synthetic"] = (
            "not followed" if mutation == "unknown-field" else 1
        )
        raw = json.dumps(doc)
    content(entry, raw)
    assert assess(data)["runs"][0]["technical_status"] == "GAPS"


def test_invalid_contract_is_refused_before_audit_or_output(data, tmp_path):
    data["runs"][0]["start"] = None
    calls = []
    with pytest.raises(ContractError):
        API["export_bundle"](
            tmp_path / "invalid.zip", data, SimpleNamespace(log=lambda **kw: calls.append(kw))
        )
    assert calls == [] and not (tmp_path / "invalid.zip").exists()


def test_source_fingerprint_includes_imported_contract(data, tmp_path, monkeypatch):
    original = API["source_hash"]()
    replacement = tmp_path / "contract.py"
    replacement.write_text("# different implementation\n")
    # The API init file is also pinned in the same directory.
    (tmp_path / "__init__.py").write_text("# test api\n")
    monkeypatch.setattr(contract, "__file__", str(replacement))
    assert API["source_hash"]() != original


def test_retry_cannot_launder_an_unverified_clock_basis(data):
    data["runs"][2]["clock_verified"] = False
    row = assess(data)["runs"][6]
    assert row["technical_status"] == "INDETERMINATE"
    assert "retry_clock_basis_unverified" in row["unknown"]
    assert row["scientific_outcome"] == "positive"


@pytest.mark.parametrize("field", ["run_id", "sample_id", "method_revision", "instrument_id"])
@pytest.mark.parametrize("value", [None, "", "   ", "x" * 513, "\ud800"])
def test_identity_declarations_are_bounded_utf8(data, field, value):
    data["runs"][0][field] = value
    with pytest.raises(ContractError) as error:
        validate_fixture(data)
    assert error.value.code in {"invalid_text", "invalid_utf8"}
    assert error.value.path == f"$.runs[0].{field}"


def test_valid_collection_and_text_boundaries(data):
    run = deepcopy(data["runs"][0])
    run["attachments"] = []
    run["context_events"] = [
        dict(data["runs"][4]["context_events"][0], id=f"event-{i}") for i in range(20)
    ]
    data["declared_by"] = "x" * 512
    data["runs"] = [dict(deepcopy(run), run_id=f"run-{i}") for i in range(100)]
    assert assess(data)["attempts_total"] == 100


def test_demo_runner_returns_json_error_without_traceback(data, tmp_path):
    import subprocess
    import sys

    data["runs"][0]["start"] = None
    runner = tmp_path / "runner"
    runner.mkdir()
    for name in ("run_demo.py", "evidence_demo.py"):
        (runner / name).write_bytes((DEMO / name).read_bytes())
    (runner / "fixture.json").write_text(json.dumps(data))
    output = tmp_path / "output"
    result = subprocess.run(
        [sys.executable, str(runner / "run_demo.py"), "--out-dir", str(output)],
        text=True,
        capture_output=True,
        timeout=30,
    )
    assert result.returncode == 2 and result.stdout == ""
    assert json.loads(result.stderr)["error"] == {
        "schema": "iaiops.lab-contract-error/v1",
        "code": "invalid_timestamp",
        "path": "$.runs[0].start",
    }
    assert not (output / "evidence.zip").exists()


@pytest.mark.parametrize("value", [[], None, {"files": []}])
def test_malformed_manifest_shape_is_refused_without_attribute_errors(data, tmp_path, value):
    import zipfile

    from iaiops.core.governance.audit import AuditEngine

    bundle = tmp_path / "shape.zip"
    API["export_bundle"](bundle, data, AuditEngine(tmp_path / "audit.db"))
    with zipfile.ZipFile(bundle) as z:
        entries = {name: z.read(name) for name in z.namelist()}
    entries["manifest.json"] = json.dumps(value).encode()
    with zipfile.ZipFile(bundle, "w") as z:
        for name, body in entries.items():
            z.writestr(name, body)
    with pytest.raises(ValueError, match="Incompatible evaluator"):
        API["replay"](bundle)
