"""Independent Tahu encoding → real MQTT broker → released iaiops tap.

This tests decoder interoperability, not a complete Tahu EoN state machine/TCK.
"""

from __future__ import annotations

import argparse
import base64
import hashlib
import json
import os
import subprocess
import sys
import threading
import time
from datetime import datetime
from pathlib import Path

import paho.mqtt.client as mqtt

from iaiops.core.runtime.config import TargetConfig
from iaiops.core.runtime.connection import mqtt_tap_session
from iaiops.core.runtime.session_factory import OTNoReadingError


def eventually(read, expected=None, error=None):
    deadline = time.monotonic() + 2
    while time.monotonic() < deadline:
        try:
            result = read()
            if error is None and result[0] == expected:
                return result
        except OTNoReadingError as exc:
            if error and error in str(exc):
                return str(exc)
        time.sleep(0.03)
    raise AssertionError(f"observation did not reach expected value/error: {expected}, {error}")


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--tahu-core", required=True, type=Path)
    parser.add_argument("--port", type=int, default=18883)
    args = parser.parse_args()
    lock = json.loads(Path(__file__).with_name("source-lock.json").read_text())
    for name, digest in lock["source_sha256"].items():
        if hashlib.sha256((args.tahu_core / name).read_bytes()).hexdigest() != digest:
            parser.error(f"Pinned Tahu source mismatch: {name}")
    env = dict(
        os.environ,
        PYTHONPATH=str(args.tahu_core.resolve()),
        PROTOCOL_BUFFERS_PYTHON_IMPLEMENTATION="python",
    )
    fixture = json.loads(
        subprocess.check_output(
            [sys.executable, str(Path(__file__).with_name("encode_fixture.py"))],
            env=env,
            timeout=15,
        )
    )
    client = mqtt.Client(mqtt.CallbackAPIVersion.VERSION2)
    client.connect("127.0.0.1", args.port)
    client.loop_start()
    target = TargetConfig(
        name="tahu-interop",
        protocol="mqtt",
        host="127.0.0.1",
        port=args.port,
        topic="spBv1.0/iaiops-community/#",
        stale_after_s=3.0,
        timeout_s=3.0,
    )
    results = []
    pubacks = []
    observed = []
    processed = threading.Condition()
    prefix = "spBv1.0/iaiops-community"
    power = "iaiops-community/node:Power"
    energy = "iaiops-community/node:Energy"

    def publish_frame(topic, key):
        payload = base64.b64decode(fixture[key])
        digest = hashlib.sha256(payload).hexdigest()
        with processed:
            start = len(observed)
        info = client.publish(topic, payload, qos=1)
        info.wait_for_publish(timeout=3)
        assert info.is_published(), "QoS 1 publish not acknowledged"
        with processed:
            assert processed.wait_for(
                lambda: any(
                    row["topic"] == topic and row["sha256"] == digest for row in observed[start:]
                ),
                timeout=3,
            ), "installed tap did not process the broker-delivered frame"
        pubacks.append({"mid": info.mid, "topic": topic, "sha256": digest})

    def publish(kind, key):
        publish_frame(f"{prefix}/{kind}/node", key)

    try:
        with mqtt_tap_session(target) as reader:
            tap = reader.iaiops_uns_tap
            original_on_message = tap.on_message

            def observe_message(topic, payload):
                original_on_message(topic, payload)
                with processed:
                    observed.append({"topic": topic, "sha256": hashlib.sha256(payload).hexdigest()})
                    processed.notify_all()

            # Observe completion after the installed decoder consumes real broker bytes.
            tap.on_message = observe_message
            eventually(
                lambda: tap.read("iaiops-community/node:Unpublished"),
                error="Nothing has been published",
            )
            results.append("never-published point is a gap")
            publish("NBIRTH", "birth")
            value, timestamp = eventually(lambda: tap.read(power), 42.0)
            results.append("Tahu NBIRTH named metric")
            assert (
                int(datetime.fromisoformat(timestamp).timestamp() * 1000) == fixture["timestamp_ms"]
            )
            results.append("epoch-millisecond source timestamp")
            publish("NDATA", "data")
            eventually(lambda: tap.read(power), 43.0)
            results.append("alias-only NDATA")

            # Device frames use their own topic suffix and alias namespace.
            def device_publish(kind, key):
                publish_frame(f"{prefix}/{kind}/node/device", key)

            device_publish("DBIRTH", "device_birth")
            for metric, expected in [
                ("Count", -7),
                ("Running", True),
                ("Label", "pump-a"),
                ("Power", 12.5),
            ]:
                eventually(
                    lambda metric=metric: tap.read(f"iaiops-community/node/device:{metric}"),
                    expected,
                )
            results.append("Tahu device Int32/Boolean/String/Double")
            device_publish("DDATA", "device_data")
            eventually(lambda: tap.read("iaiops-community/node/device:Power"), 13.5)
            results.append("device alias-only DDATA")
            device_ref = "iaiops-community/node/device:Power"
            before_history = tap.read(device_ref)
            received_before = time.monotonic()
            time.sleep(2.2)
            device_publish("DDATA", "device_history")
            assert tap.read(device_ref) == before_history, (
                "history replaced the live value/timestamp"
            )
            time.sleep(max(0, received_before + 3.1 - time.monotonic()))
            try:
                tap.read(device_ref)
            except OTNoReadingError as exc:
                assert "stale_after_s" in str(exc)
            else:
                raise AssertionError("historical data renewed live freshness")
            results.append("broker-delivered history preserves live value and original expiry")
            device_publish("DDEATH", "device_death")
            eventually(lambda: tap.read("iaiops-community/node/device:Power"), error="DEAD")
            results.append("DDEATH refuses device cache")
            device_publish("DBIRTH", "device_birth")
            eventually(lambda: tap.read("iaiops-community/node/device:Power"), 12.5)
            publish("NDEATH", "death")
            eventually(lambda: tap.read(power), error="DEAD")
            eventually(lambda: tap.read("iaiops-community/node/device:Power"), error="DEAD")
            results.append("NDEATH refuses node and child-device cache")
            publish("NBIRTH", "rebirth")
            eventually(lambda: tap.read(energy), 44.0)
            eventually(lambda: tap.read(power), error="Nothing has been published")
            results.append("NBIRTH replaces alias and removes old metric")
            time.sleep(3.2)
            eventually(lambda: tap.read(energy), error="stale_after_s")
            results.append("silence refuses stale value")
    finally:
        client.disconnect()
        client.loop_stop()
    print(
        json.dumps(
            {
                "status": "PASS",
                "checks": results,
                "input_fixture": fixture,
                "qos1_pubacks": pubacks,
                "tap_received_frames": observed,
                "tahu_commit": "5736e404889d4b95910613040a99ba79589ffb13",
            },
            indent=2,
        )
    )


if __name__ == "__main__":
    main()
