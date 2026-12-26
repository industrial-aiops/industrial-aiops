"""Synthetic algorithm/continuity regressions, not field accuracy evidence."""

from copy import deepcopy
from datetime import UTC, datetime, timedelta

import pytest

from iaiops.core.brain.drift import slow_drift


def rows(values, start=0, step=900):
    return [
        {
            "ts": (
                datetime(2026, 1, 1, tzinfo=UTC) + timedelta(seconds=start + i * step)
            ).isoformat(),
            "tag": "temperature",
            "quality": "good",
            "value": v,
        }
        for i, v in enumerate(values)
    ]


def assess(values, **kw):
    return slow_drift(rows([-1, 1] * 60), rows(values, start=120 * 900), "temperature", 901, **kw)


@pytest.mark.parametrize("sign", [1, -1])
def test_in_band_slow_drift_is_cited_and_directional(sign):
    values = [sign * i * 0.025 for i in range(120)]
    report = assess(values, lower=-5, upper=5)
    assert report["status"] == "drift"
    assert report["signal"]["direction"] == ("up" if sign == 1 else "down")
    assert report["signal"]["eta_to_limit_s"] > 0
    assert len(report["samples"]) == 20
    assert abs(values[-1]) < 4  # old conservative band + MAD margin
    assert report == assess(values, lower=-5, upper=5)


def test_stationary_and_single_spike_do_not_signal():
    assert assess([-1, 1] * 60)["status"] == "no_signal"
    assert assess([0] * 119 + [100])["status"] == "no_signal"


@pytest.mark.parametrize("mutation", ["bad", "unknown", "blind", "nan", "gap", "clock"])
def test_invalid_latest_evidence_abstains(mutation):
    ref = rows([-1, 1] * 60)
    sample = rows([i * 0.025 for i in range(120)], start=120 * 900)
    if mutation in ("bad", "unknown"):
        sample[-1]["quality"] = mutation
    elif mutation == "blind":
        sample[-1]["blind"] = True
    elif mutation == "nan":
        sample[-1]["value"] = float("nan")
    elif mutation == "clock":
        sample[-1]["ts"] = "not-a-clock"
    else:
        sample[-1]["ts"] = (datetime(2026, 2, 1, tzinfo=UTC)).isoformat()
    assert slow_drift(ref, sample, "temperature", 901)["status"] == "insufficient_data"


def test_reference_refusal_change_and_no_mutation():
    ref = rows([-1, 1] * 60)
    sample = rows([2] * 60, start=120 * 900)
    original = deepcopy((ref, sample))
    assert (
        slow_drift(ref, sample, "temperature", 901, changes=[{"ts": sample[0]["ts"]}])["status"]
        == "insufficient_data"
    )
    assert slow_drift(rows([0] * 120), sample, "temperature", 901)["status"] == "insufficient_data"
    assert slow_drift(ref[:5], sample, "temperature", 901)["status"] == "insufficient_data"
    assert (ref, sample) == original


def test_overlap_and_nonmonotonic_input_rejected():
    with pytest.raises(ValueError, match="after"):
        slow_drift(rows([-1, 1] * 60), rows([1] * 30), "temperature", 901)
    with pytest.raises(ValueError, match="increasing"):
        slow_drift(rows([-1, 1] * 60)[::-1], [], "temperature", 901)


@pytest.mark.parametrize("gap", [0, -1, float("nan"), True])
def test_bad_policy_rejected(gap):
    with pytest.raises(ValueError):
        slow_drift(rows([-1, 1] * 60), rows([0] * 40, start=120 * 900), "temperature", gap)


@pytest.mark.parametrize("position", [30, 60, 90])
def test_recovered_spike_is_not_persistent_drift(position):
    values = [0] * 120
    values[position] = 100
    assert assess(values[: position + 5])["status"] == "no_signal"
    assert assess(values)["status"] == "no_signal"


def test_cli_and_mcp_share_the_engine(tmp_path, monkeypatch):
    import inspect
    import json

    from typer.testing import CliRunner

    from iaiops.cli.baseline import baseline_app
    from iaiops.core.governance import audit
    from mcp_server.tools.baseline_tools import slow_drift_analysis

    payload = {
        "reference": rows([-1, 1] * 60),
        "samples": rows([i * 0.025 for i in range(120)], start=120 * 900),
        "tag": "temperature",
        "max_gap_s": 901,
    }
    expected = slow_drift(**payload)
    assert inspect.unwrap(slow_drift_analysis)(**payload) == expected
    events = []

    class Audit:
        def log(self, **event):
            events.append(event)
            return True

    monkeypatch.setattr(audit, "get_engine", lambda: Audit())
    source = tmp_path / "input.json"
    source.write_text(json.dumps(payload))
    result = CliRunner().invoke(baseline_app, ["drift", "--input", str(source)])
    assert result.exit_code == 0, result.output
    assert json.loads(result.stdout) == expected
    assert events[0]["params"]["input_sha256"]
    monkeypatch.setattr(Audit, "log", lambda self, **event: False)
    refused = CliRunner().invoke(baseline_app, ["drift", "--input", str(source)])
    assert refused.exit_code == 1
    assert "audit failed" in refused.output.lower()
