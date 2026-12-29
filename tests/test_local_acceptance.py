"""Acceptance drivers must distinguish observed failures from unavailable evidence."""

import importlib
import json
import subprocess
from pathlib import Path

import pytest

from iaiops.connectors.sparkplug.transport import _translate_mqtt
from iaiops.core.runtime.config import TargetConfig
from iaiops.core.runtime.session_factory import OTConnectionError, make_session


@pytest.fixture
def labs(monkeypatch):
    monkeypatch.syspath_prepend(str(Path(__file__).parents[1] / "scripts" / "community"))
    return importlib.import_module("local_lab")


def session(connect=None):
    # Use the production session wrapper, which translates exceptions from its body.
    wrapper = make_session(
        protocol="mqtt", build=lambda target: object(), connect=connect, translate=_translate_mqtt
    )
    return wrapper(TargetConfig(name="local", protocol="mqtt", host="127.0.0.1"))


def test_successful_session_cannot_pass_a_refusal_check(labs):
    mqtt = importlib.import_module("mqtt_tls_lab")
    with pytest.raises(RuntimeError, match="unexpectedly accepted"):
        mqtt.expect_refusal("wrong_ca", session(), "unused")


def test_offline_broker_does_not_prove_certificate_rejection(labs):
    mqtt = importlib.import_module("mqtt_tls_lab")

    def down(client, target):
        raise ConnectionRefusedError("offline")

    with pytest.raises(OTConnectionError, match="offline"):
        mqtt.expect_refusal("expired_server_certificate", session(down), "unused")


def test_cleanup_failure_keeps_original_error_and_attempts_remaining_resources(
    labs, monkeypatch, tmp_path
):
    remaining = {"container": {"stuck", "second"}, "volume": {"data"}, "network": {"lab"}}
    output = tmp_path / "run.json"

    def docker(kind, action, *args):
        if action == "ls":
            return "\n".join(sorted(remaining[kind], reverse=True))
        resource = args[-1]
        if resource == "stuck":
            raise subprocess.CalledProcessError(1, "docker")
        remaining[kind].remove(resource)

    monkeypatch.setattr(labs, "docker", docker)
    with pytest.raises(ValueError, match="private detail"):
        with labs.receipt(output) as report, labs.DockerLab("test", report):
            raise ValueError("private detail")
    assert remaining == {"container": {"stuck"}, "volume": set(), "network": set()}
    contents = output.read_text()
    assert "private detail" not in contents
    receipt = json.loads(contents)
    assert receipt["status"] == "ERROR" and receipt["error_type"] == "ValueError"
    assert not receipt["cleanup"] and receipt["cleanup_failed"] == ["container"]


@pytest.mark.parametrize("checks", [[], [{"case": "incomplete"}], [{"passed": False}]])
def test_incomplete_evidence_cannot_pass(labs, tmp_path, checks):
    path = tmp_path / "summary.json"
    with pytest.raises(RuntimeError):
        with labs.receipt(path) as report:
            report["checks"].extend(checks)
    assert json.loads(path.read_text())["status"] == "ERROR"
    with pytest.raises(FileExistsError), labs.receipt(path):
        pytest.fail("Existing evidence was overwritten")


def sample_export():
    values = {
        "iaiops.audit.events": {"asInt": "1"},
        "iaiops.audit.errors": {"asInt": "0"},
        "iaiops.audit.available": {"asInt": "1"},
        "iaiops.process.uptime": {"asDouble": 0.01},
    }
    metrics = [{"name": name, "gauge": {"dataPoints": [point]}} for name, point in values.items()]
    scope = {"scope": {"name": "iaiops.edge.health"}, "metrics": metrics}
    resource = {"attributes": [{"key": "service.name", "value": {"stringValue": "iaiops-margo"}}]}
    return {"resourceMetrics": [{"resource": resource, "scopeMetrics": [scope]}]}


@pytest.mark.parametrize("fault", ["missing", "empty", "value", "attributes"])
def test_bad_export_cannot_hide_behind_a_valid_export(labs, fault):
    otlp = importlib.import_module("published_otlp_lab")
    good = json.dumps(sample_export())
    assert otlp.validate_metrics(good)["collector_records"] == 1
    bad = sample_export()
    metrics = bad["resourceMetrics"][0]["scopeMetrics"][0]["metrics"]
    points = metrics[0]["gauge"]["dataPoints"]
    if fault == "missing":
        metrics.pop()
    elif fault == "empty":
        points.clear()
    elif fault == "value":
        points[0]["asInt"] = "0"
    else:
        points[0]["attributes"] = [{"key": "unexpected", "value": {"stringValue": "private"}}]
    with pytest.raises(RuntimeError):
        otlp.validate_metrics(good + "\n" + json.dumps(bad))
