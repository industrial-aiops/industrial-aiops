"""Regression coverage for scoped community review and evidence tools."""

import hashlib
import importlib.util
import json
import threading
from datetime import datetime
from http.server import BaseHTTPRequestHandler, HTTPServer
from pathlib import Path

import pytest


def module(name):
    spec = importlib.util.spec_from_file_location(
        name, Path(__file__).parents[1] / "scripts/community" / f"{name}.py"
    )
    loaded = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(loaded)
    return loaded


freshness = module("seapath_freshness_review")
onboarding = module("margo_onboarding_review")
capture = module("fledge_capture_review")
feed = module("fledge_lab_feed")
atomic = module("margo_atomic_review")


@pytest.mark.parametrize(
    "text,age,expected",
    [
        ("seapath_lvm_collect_success 1\n", 20, "fresh_observation"),
        ("seapath_lvm_collect_success 1\n", 200, "stale"),
        ("seapath_lvm_collect_success 0\n", 20, "collection_failed"),
        ("seapath_lvm_collect_success 0\n", 200, "stale"),
        ("seapath_lvm_collect_success 1\n", -1, "unknown_clock"),
        ("", 20, "unknown_format"),
        ("seapath_lvm_collect_success NaN\n", 20, "unknown_format"),
        ("seapath_lvm_collect_success 1\nseapath_lvm_collect_success 0\n", 20, "unknown_format"),
    ],
)
def test_stale_or_failed_collection_never_becomes_a_current_success(text, age, expected):
    assert freshness.classify(text, age, 120)[0] == expected


def test_missing_source_is_unavailable(tmp_path):
    assert freshness.inspect(tmp_path / "missing.prom", 120, 100)["state"] == "unavailable"


def manifest(tmp_path):
    rows = []
    for version in ["1", "2"]:
        descriptor = tmp_path / f"{version}.yaml"
        descriptor.write_text(
            f"id: example.app\nmetadata:\n  name: Example\n  version: '{version}'\n"
        )
        rows.append(
            dict(
                reference=f"registry.example/lab/app{version}:latest",
                digest="sha256:" + version * 64,
                cli_package=f"app{version}",
                descriptor=descriptor.name,
            )
        )
    path = tmp_path / "manifest.json"
    path.write_text(json.dumps(dict(packages=rows)))
    return path, rows


def test_two_versions_keep_shared_identity_but_distinct_artifacts(tmp_path):
    path, _ = manifest(tmp_path)
    result = onboarding.load_plan(path)
    assert result["application_id"] == "example.app"
    assert result["versions"] == ["1", "2"]


@pytest.mark.parametrize(
    "invalid", ["same_digest", "same_version", "different_name", "credentials"]
)
def test_invalid_review_fixture_is_rejected_before_any_wfm_command(tmp_path, invalid):
    path, rows = manifest(tmp_path)
    if invalid == "same_digest":
        rows[1]["digest"] = rows[0]["digest"]
    elif invalid == "credentials":
        rows[0]["password"] = "must-not-be-archived"
    else:
        descriptor = tmp_path / rows[1]["descriptor"]
        text = descriptor.read_text()
        text = (
            text.replace("version: '2'", "version: '1'")
            if invalid == "same_version"
            else text.replace("name: Example", "name: Other")
        )
        descriptor.write_text(text)
    path.write_text(json.dumps(dict(packages=rows)))
    with pytest.raises(ValueError):
        onboarding.load_plan(path)


def callback(value, reason="triggered", notification="iaiops-lab"):
    return dict(
        kind="actual_plugin_callback",
        notification=notification,
        received_unix_ms=123,
        encoding="latin1-bytes",
        reason_raw=json.dumps(dict(reason=reason, data=dict(value=value))),
    )


def expectations():
    return dict(
        notification="iaiops-lab",
        cases=[
            dict(name="trigger", reason="triggered", value_path=["data", "value"], value=87.3),
            dict(name="clear", reason="cleared", value_path=["data", "value"], value=50),
        ],
    )


def test_capture_requires_ordered_trigger_and_clear_with_original_values():
    result = capture.check([callback(87.3), callback(50, "cleared")], expectations())
    assert [row["record_index"] for row in result] == [0, 1]


@pytest.mark.parametrize(
    "rows",
    [
        [],
        [callback(87.3)],
        [callback(50, "cleared"), callback(87.3)],
        [callback(87.3, notification="other"), callback(50, "cleared")],
        [callback(1), callback(50, "cleared")],
    ],
)
def test_missing_reordered_or_mismatched_callback_is_not_a_pass(rows):
    with pytest.raises(ValueError):
        capture.check(rows, expectations())


@pytest.mark.parametrize(
    "url",
    [
        "http://192.168.1.21:8081/",
        "http://localhost:8081/",
        "https://example.org/",
        "http://user:password@127.0.0.1/",
        "http://127.0.0.1/?token=value",
        "file:///etc/passwd",
        "http://127.0.0.1/#fragment",
    ],
)
def test_lab_feed_rejects_remote_or_credential_bearing_urls(url):
    with pytest.raises(ValueError):
        feed.validate_url(url)


@pytest.mark.parametrize("url", ["http://127.0.0.1:8282/sensor", "https://[::1]:8282/sensor"])
def test_lab_feed_accepts_literal_loopback_endpoints(url):
    feed.validate_url(url)


@pytest.mark.parametrize("text", ["[]", "[true]", "[NaN]", "[Infinity]", '["87.3"]', "{}"])
def test_lab_feed_rejects_ambiguous_or_nonfinite_values(text):
    with pytest.raises(ValueError):
        feed.parse_values(text)


def test_window_inputs_are_explicit_and_keep_their_order():
    assert feed.parse_values("[85, 90, 95, 50]") == [85, 90, 95, 50]


def test_lab_feed_receipt_preserves_wire_timestamp_and_request_hash(tmp_path, monkeypatch):
    bodies = []

    class Receiver(BaseHTTPRequestHandler):
        def do_POST(self):  # noqa: N802 - stdlib HTTP handler interface
            bodies.append(self.rfile.read(int(self.headers["Content-Length"])))
            self.send_response(200)
            self.end_headers()
            self.wfile.write(b"accepted synthetic reading")

        def log_message(self, *args):
            pass

    with HTTPServer(("127.0.0.1", 0), Receiver) as server:
        worker = threading.Thread(
            target=server.serve_forever, kwargs={"poll_interval": 0.05}, daemon=True
        )
        worker.start()
        output = tmp_path / "feed.json"
        monkeypatch.setattr(
            "sys.argv",
            [
                "fledge_lab_feed.py",
                "--url",
                f"http://127.0.0.1:{server.server_port}/sensor-reading",
                "--out",
                str(output),
                "--execute",
                "--lab-ack",
                "--values",
                "[87.3]",
                "--interval-s",
                "1",
            ],
        )
        try:
            feed.main()
        finally:
            server.shutdown()
            worker.join(timeout=2)
        assert not worker.is_alive()

    assert len(bodies) == 1
    reading = json.loads(bodies[0])[0]
    assert reading["asset"] == "iaiops_lab"
    assert reading["readings"] == {"value": 87.3}
    datetime.strptime(reading["timestamp"], "%Y-%m-%dT%H:%M:%S.%fZ")
    report = json.loads(output.read_text())
    assert report["status"] == "readings_sent_callbacks_not_yet_verified"
    assert report["interval_s"] == 1
    assert report["receipts"][0]["source_timestamp"] == reading["timestamp"]
    assert report["receipts"][0]["request_sha256"] == hashlib.sha256(bodies[0]).hexdigest()


def test_oras_and_easycli_must_address_the_same_registry(tmp_path):
    path, _ = manifest(tmp_path)
    plan = onboarding.load_plan(path)
    onboarding.verify_routing(plan, "registry.example/lab")
    with pytest.raises(ValueError, match="effective EasyCLI"):
        onboarding.verify_routing(plan, "other-registry.example/lab")


def test_failed_easycli_command_sets_process_failure_and_preserves_receipt(tmp_path, monkeypatch):
    path, rows = manifest(tmp_path)
    output = tmp_path / "result"
    monkeypatch.setattr(onboarding, "cli_registry", lambda _: "registry.example/lab")
    monkeypatch.setattr(
        onboarding.subprocess,
        "check_output",
        lambda args, **kw: json.dumps(
            {"digest": next(row["digest"] for row in rows if row["reference"] == args[-1])}
        ).encode(),
    )
    monkeypatch.setattr(onboarding, "receipt", lambda command: (7, {"returncode": 7}))
    monkeypatch.setattr(
        "sys.argv",
        [
            "review",
            "--manifest",
            str(path),
            "--easy-cli",
            "unused",
            "--out",
            str(output),
            "--execute",
            "--lab-ack",
        ],
    )
    with pytest.raises(SystemExit) as exit_status:
        onboarding.main()
    assert exit_status.value.code == 1
    assert json.loads((output / "review.json").read_text())["status"] == "command_failed"


def test_missing_original_source_is_blocked_not_an_expected_regression(tmp_path, monkeypatch):
    output = tmp_path / "atomic"

    def missing(*args):
        raise FileNotFoundError("source unavailable")

    monkeypatch.setattr(atomic, "extract", missing)
    monkeypatch.setattr(
        "sys.argv",
        [
            "review",
            "--source",
            "unused",
            "--sandbox-source",
            "unused",
            "--out",
            str(output),
            "--execute",
        ],
    )
    with pytest.raises(FileNotFoundError):
        atomic.main()
    result = json.loads((output / "review.json").read_text())
    assert result["status"] == "blocked"
    assert result["runs"] == []
