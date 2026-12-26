"""Synthetic replay tests; no field/TEP claims or autonomous confirmations."""

import json
from copy import deepcopy
from pathlib import Path

import pytest

from iaiops.core.reporting.shift import assess, render


def example():
    drift = json.loads((Path(__file__).parents[1] / "demo/process-drift/input.json").read_text())
    rows = drift["samples"]
    start, end = rows[0]["ts"], rows[-1]["ts"]
    return {
        "schema": "iaiops.shift-input/v1",
        "context": "Entirely synthetic fixture; not plant evidence",
        "declared_by": "synthetic fixture author",
        "window": {"start": start, "end": end},
        "max_gap_s": drift["max_gap_s"],
        "drift": {**drift, "unit": "synthetic unit", "condition": "simulation"},
        "loops": [
            {
                "id": "synthetic loop",
                "pv_ref": "declared.PV",
                "sp_ref": "declared.SP",
                "op_ref": "declared.OP",
                "unit": "synthetic unit",
                "policy": {"offset_band": 1, "op_min": 0, "op_max": 100},
                "samples": [
                    {"ts": r["ts"], "pv": r["value"], "sp": 0, "op": 50, "quality": "good"}
                    for r in rows
                ],
            }
        ],
        "alarms": {
            "complete": True,
            "events": [
                {"timestamp": r["ts"], "source": "synthetic A", "state": "ACTIVE"}
                for r in rows[:12]
            ],
        },
    }


def test_engines_compose_and_html_is_byte_deterministic():
    from iaiops.core.brain.control_loop import control_loop_health
    from iaiops.core.brain.drift import slow_drift

    data = example()
    before = deepcopy(data)
    report = assess(data)
    assert all(r["confirmation"] == "待人确认" for r in report["sections"])
    assert report["sections"][0]["result"] == slow_drift(
        **{k: v for k, v in data["drift"].items() if k not in {"unit", "condition"}}
    )
    loop = data["loops"][0]
    assert report["sections"][2]["result"] == control_loop_health(loop["samples"], **loop["policy"])
    original = render(data)
    assert original == render(data) and data == before
    data["narration"] = "LLM text has no influence"
    assert original == render(data)
    assert b"<svg" in original and b"<script" not in original


def test_missing_is_never_presented_as_healthy():
    data = example()
    for key in ("drift", "loops", "alarms"):
        del data[key]
    assert all(r["status"] == "insufficient_data" for r in assess(data)["sections"])


@pytest.mark.parametrize("issue", ["quality", "gap", "bad-number"])
def test_loop_bad_evidence_abstains(issue):
    data = example()
    row = data["loops"][0]["samples"][20]
    if issue == "quality":
        row["quality"] = "bad"
    elif issue == "gap":
        del data["loops"][0]["samples"][10:20]
    else:
        row["pv"] = "unknown"
    assert assess(data)["sections"][2]["status"] == "insufficient_data"


@pytest.mark.parametrize("issue", ["mapping", "clock", "alarm-completeness", "loop-policy"])
def test_invalid_declarations_refuse(issue):
    data = example()
    if issue == "mapping":
        data["declared_by"] = ""
    elif issue == "clock":
        data["drift"]["samples"][-1]["ts"] = "2026-01-01"
    elif issue == "loop-policy":
        data["loops"][0]["policy"]["op_max"] = 0
    else:
        data["alarms"]["complete"] = False
    with pytest.raises(ValueError):
        render(data)


def test_untrusted_labels_are_escaped():
    data = example()
    data["declared_by"] = '<script>alert("x")</script>'
    html = render(data).decode()
    assert "<script>" not in html and "&lt;script&gt;" in html


def test_cli_audit_failure_and_no_overwrite(tmp_path, monkeypatch):
    from typer import Typer
    from typer.testing import CliRunner

    from iaiops.cli.shift_brief import shift_brief_cmd
    from iaiops.core.governance import audit

    class Audit:
        def log(self, **event):
            return True

    monkeypatch.setattr(audit, "get_engine", lambda: Audit())
    app = Typer()
    app.command()(shift_brief_cmd)
    source, out = tmp_path / "input.json", tmp_path / "brief.html"
    source.write_text(json.dumps(example()))
    args = ["--input", str(source), "--out", str(out)]
    runner = CliRunner()
    success = runner.invoke(app, args)
    assert success.exit_code == 0, success.output
    assert out.read_bytes() == render(example())
    assert out.stat().st_mode & 0o777 == 0o600
    before = out.read_bytes()
    assert runner.invoke(app, args).exit_code != 0
    assert out.read_bytes() == before
    out.unlink()
    monkeypatch.setattr(Audit, "log", lambda self, **event: False)
    assert runner.invoke(app, args).exit_code == 1
    assert not out.exists()


def test_same_clock_alarm_burst_abstains_instead_of_dividing_by_zero():
    data = example()
    for event in data["alarms"]["events"]:
        event["timestamp"] = data["window"]["start"]
    assert assess(data)["sections"][-1]["status"] == "insufficient_data"
    assert render(data)
