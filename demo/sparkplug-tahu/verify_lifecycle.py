"""Disposable loopback MQTT lifecycle checks; never sends NCMD or DCMD."""

from __future__ import annotations

import argparse
import base64
import hashlib
import importlib.metadata
import json
import os
import select
import socket
import subprocess
import sys
import tempfile
import threading
import time
from pathlib import Path

import paho.mqtt.client as mqtt

import iaiops
from iaiops.connectors.sparkplug import tap as tap_module
from iaiops.connectors.sparkplug import transport as transport_module
from iaiops.core.runtime import connection as connection_module
from iaiops.core.runtime.config import TargetConfig
from iaiops.core.runtime.connection import mqtt_tap_session
from iaiops.core.runtime.session_factory import OTNoReadingError

IMAGE = "eclipse-mosquitto@sha256:75d6662dee52c947dc9dd9c29f1d8d7ffef78ddaf38001caa09755681e8bbc98"
PREFIX = "spBv1.0/iaiops-lifecycle"
POWER = "iaiops-lifecycle/node:Power"
DEVICE = "iaiops-lifecycle/node/device:Power"


def snapshot(tap, ref):
    try:
        value, timestamp = tap.read(ref)
        return {"kind": "value", "value": value, "timestamp": timestamp}
    except OTNoReadingError as exc:
        return {"kind": "gap", "reason": str(exc)[:600]}


def until(predicate, timeout=5):
    deadline = time.monotonic() + timeout
    while time.monotonic() < deadline:
        if predicate():
            return True
        time.sleep(0.03)
    return False


def publisher(port, fixture_path):
    fixture = json.loads(fixture_path.read_text())
    client = mqtt.Client(mqtt.CallbackAPIVersion.VERSION2)
    client.will_set(f"{PREFIX}/NDEATH/node", base64.b64decode(fixture["death"]), qos=1)
    client.connect("127.0.0.1", port)
    client.loop_start()
    if not until(client.is_connected):
        raise RuntimeError("fixture publisher CONNACK missing")
    for topic, key in [("NBIRTH/node", "birth"), ("DBIRTH/node/device", "device_birth")]:
        info = client.publish(f"{PREFIX}/{topic}", base64.b64decode(fixture[key]), qos=1)
        info.wait_for_publish(3)
        assert info.is_published()
    print(json.dumps({"ready": True}), flush=True)
    # The parent kills the first child for an actual broker Last Will. The next
    # publisher receives this command and closes normally before broker restart.
    if sys.stdin.readline().strip() == "disconnect":
        client.disconnect()
        client.loop_stop()


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--publisher", type=Path, help=argparse.SUPPRESS)
    parser.add_argument("--tahu-core", type=Path)
    parser.add_argument("--port", type=int, default=18885)
    parser.add_argument("--out", type=Path)
    parser.add_argument("--execute", action="store_true")
    parser.add_argument("--lab-ack", action="store_true")
    args = parser.parse_args()
    if args.publisher:
        publisher(args.port, args.publisher)
        return
    if not args.execute or not args.lab_ack or not args.tahu_core or not args.out:
        parser.error("dedicated synthetic lab requires --execute --lab-ack --tahu-core --out")
    if not 1024 <= args.port <= 65535:
        parser.error("use a dedicated unprivileged loopback port")
    locked = json.loads(Path(__file__).with_name("source-lock.json").read_text())
    for name, expected in locked["source_sha256"].items():
        if hashlib.sha256((args.tahu_core / name).read_bytes()).hexdigest() != expected:
            parser.error(f"pinned Tahu source mismatch: {name}")
    fixture = json.loads(
        subprocess.check_output(
            [sys.executable, str(Path(__file__).with_name("encode_fixture.py"))],
            timeout=15,
            env=dict(
                os.environ,
                PYTHONPATH=str(args.tahu_core.resolve()),
                PROTOCOL_BUFFERS_PYTHON_IMPLEMENTATION="python",
            ),
        )
    )
    result = {
        "status": "ERROR",
        "iaiops": importlib.metadata.version("iaiops"),
        "broker_image": IMAGE,
        "input_fixture": fixture,
        "checks": [],
        "frames": [],
        "disconnect_reads": [],
        "reconnect_subacks": [],
    }
    direct_url = importlib.metadata.distribution("iaiops").read_text("direct_url.json")
    result["install"] = {
        "module_path": iaiops.__file__,
        "direct_url": json.loads(direct_url) if direct_url else None,
        "paho_mqtt": importlib.metadata.version("paho-mqtt"),
        "sources": {
            key: hashlib.sha256(Path(module.__file__).read_bytes()).hexdigest()
            for key, module in [
                ("tap", tap_module),
                ("transport", transport_module),
                ("connection", connection_module),
            ]
        },
    }
    name = f"iaiops-lifecycle-{os.getpid()}"
    children = []
    container = None
    control = None
    with (
        args.out.open("x") as output,
        tempfile.TemporaryDirectory(prefix="iaiops-lifecycle-") as tmp,
    ):
        fixture_path = Path(tmp) / "input.json"
        fixture_path.write_text(json.dumps(fixture))

        def check(label, passed, **evidence):
            result["checks"].append({"check": label, "passed": bool(passed), **evidence})

        def start_publisher():
            child = subprocess.Popen(
                [
                    sys.executable,
                    str(Path(__file__).resolve()),
                    "--publisher",
                    str(fixture_path),
                    "--port",
                    str(args.port),
                ],
                stdin=subprocess.PIPE,
                stdout=subprocess.PIPE,
                stderr=subprocess.PIPE,
                text=True,
            )
            children.append(child)
            if not select.select([child.stdout], [], [], 10)[0]:
                raise RuntimeError("fixture publisher did not start")
            assert json.loads(child.stdout.readline())["ready"]
            return child

        try:
            config = Path(__file__).parents[1] / "ekuiper/mosquitto.conf"
            container = subprocess.check_output(
                [
                    "docker",
                    "run",
                    "-d",
                    "--name",
                    name,
                    "--label",
                    "io.iaiops.scope=sparkplug-lifecycle",
                    "--memory",
                    "64m",
                    "--cpus",
                    "1",
                    "-p",
                    f"127.0.0.1:{args.port}:1883",
                    "--mount",
                    f"type=bind,src={config.resolve()},dst=/mosquitto/config/mosquitto.conf,readonly",
                    IMAGE,
                ],
                text=True,
            ).strip()

            def broker_listening():
                try:
                    with socket.create_connection(("127.0.0.1", args.port), timeout=0.2):
                        return True
                except OSError:
                    return False

            if not until(broker_listening):
                raise RuntimeError("disposable broker did not listen on its reserved port")
            target = TargetConfig(
                name="lifecycle-lab",
                protocol="mqtt",
                host="127.0.0.1",
                port=args.port,
                topic=f"{PREFIX}/#",
                stale_after_s=20,
                timeout_s=5,
            )
            with mqtt_tap_session(target) as reader:
                tap = reader.iaiops_uns_tap
                original_message = reader.on_message
                original_disconnect = reader.on_disconnect
                original_connect = reader.on_connect
                original_subscribe = reader.on_subscribe
                disconnected, connected, subscribed = (threading.Event() for _ in range(3))

                def message(client, userdata, payload):
                    original_message(client, userdata, payload)
                    result["frames"].append(
                        {
                            "topic": payload.topic,
                            "sha256": hashlib.sha256(payload.payload).hexdigest(),
                        }
                    )

                def disconnect(*callback_args):
                    if original_disconnect:
                        original_disconnect(*callback_args)
                    result["disconnect_reads"].append(snapshot(tap, POWER))
                    disconnected.set()

                def connect(*callback_args):
                    if original_connect:
                        original_connect(*callback_args)
                    connected.set()

                def subscribe(client, userdata, mid, codes, properties=None):
                    if original_subscribe:
                        original_subscribe(client, userdata, mid, codes, properties)
                    result["reconnect_subacks"].append(
                        {"mid": mid, "codes": [int(c.value) for c in codes]}
                    )
                    if codes and not any(c.is_failure for c in codes):
                        subscribed.set()

                reader.on_message, reader.on_disconnect = message, disconnect
                reader.on_connect, reader.on_subscribe = connect, subscribe
                first = start_publisher()
                assert until(lambda: snapshot(tap, POWER).get("value") == 42)
                assert until(lambda: snapshot(tap, DEVICE).get("value") == 12.5)
                first.kill()
                first.wait(5)
                will_received = until(
                    lambda: any(row["topic"].endswith("/NDEATH/node") for row in result["frames"])
                )
                check("actual ungraceful publisher death delivers broker Last Will", will_received)
                check(
                    "Last Will refuses node cache before the 20-second freshness limit",
                    "DEAD" in snapshot(tap, POWER).get("reason", ""),
                )
                check(
                    "parent Last Will refuses device cache",
                    "DEAD" in snapshot(tap, DEVICE).get("reason", ""),
                )
                second = start_publisher()
                check(
                    "fresh node/device births recover after Last Will",
                    until(lambda: snapshot(tap, DEVICE).get("value") == 12.5),
                )
                second.stdin.write("disconnect\n")
                second.stdin.flush()
                second.wait(5)
                subprocess.run(
                    ["docker", "restart", "--time", "2", container],
                    check=True,
                    capture_output=True,
                    timeout=20,
                )
                check("reader observes broker disconnect", disconnected.wait(3))
                check(
                    "disconnect invalidates the still-fresh cache",
                    bool(result["disconnect_reads"])
                    and result["disconnect_reads"][0]["kind"] == "gap",
                )
                check("reader reconnects at transport level", connected.wait(5))
                check("reconnect restores a successful subscription", subscribed.wait(3))
                control = mqtt.Client(mqtt.CallbackAPIVersion.VERSION2)
                control.connect("127.0.0.1", args.port)
                control.loop_start()
                assert until(control.is_connected)
                for suffix, key in [("NDATA/node", "data"), ("NBIRTH/node", "rebirth")]:
                    info = control.publish(
                        f"{PREFIX}/{suffix}", base64.b64decode(fixture[key]), qos=1
                    )
                    info.wait_for_publish(3)
                    assert info.is_published()
                    if key == "data":
                        time.sleep(0.2)
                        check(
                            "old alias-only data cannot revive the pre-disconnect schema",
                            snapshot(tap, POWER)["kind"] == "gap",
                        )
                    else:
                        check(
                            "fresh rebirth after reconnect delivers the new schema",
                            until(
                                lambda: (
                                    snapshot(tap, "iaiops-lifecycle/node:Energy").get("value") == 44
                                )
                            ),
                        )
                        check(
                            "rebirth removes the previous metric",
                            snapshot(tap, POWER)["kind"] == "gap",
                        )
            result["status"] = "PASS" if all(row["passed"] for row in result["checks"]) else "FAIL"
        except Exception as exc:
            result["error"] = f"{type(exc).__name__}: {exc}"
        finally:
            if control:
                control.disconnect()
                control.loop_stop()
            for child in children:
                if child.poll() is None:
                    child.kill()
                    child.wait(5)
            if container:
                result["cleanup"] = (
                    subprocess.run(
                        ["docker", "rm", "-f", container], capture_output=True, timeout=15
                    ).returncode
                    == 0
                )
            json.dump(result, output, indent=2)
            output.write("\n")
    print(json.dumps({"status": result["status"], "checks": result["checks"]}, indent=2))
    if result["status"] != "PASS":
        raise SystemExit(1)


if __name__ == "__main__":
    main()
