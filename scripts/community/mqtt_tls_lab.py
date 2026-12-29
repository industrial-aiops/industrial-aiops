"""Owned loopback Mosquitto mTLS/auth/reconnect test, with no OT device traffic."""

from __future__ import annotations

import argparse
import hashlib
import importlib.metadata
import json
import os
import secrets
import socket
import subprocess
import tempfile
import time
from pathlib import Path

from local_pki_fixture import create

IMAGE = "eclipse-mosquitto@sha256:75d6662dee52c947dc9dd9c29f1d8d7ffef78ddaf38001caa09755681e8bbc98"


def docker(*args):
    return subprocess.check_output(
        ["docker", *args], text=True, stderr=subprocess.STDOUT, timeout=35
    )


def eventually(predicate, timeout=12):
    deadline = time.monotonic() + timeout
    while time.monotonic() < deadline:
        if predicate():
            return
        time.sleep(0.05)
    raise RuntimeError("Bounded MQTT observation timed out")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--out", type=Path, required=True)
    parser.add_argument("--execute", action="store_true")
    parser.add_argument("--lab-ack", action="store_true")
    args = parser.parse_args()
    if not args.execute or not args.lab_ack:
        parser.error("Requires --execute --lab-ack for owned disposable lab resources")
    if args.out.exists():
        parser.error("Output already exists; use a new receipt path")
    report = dict(status="ERROR", broker_image=IMAGE, checks=[])
    owned = []
    publisher = None
    with tempfile.TemporaryDirectory(prefix="iaiops-mqtt-tls-") as directory:
        root = Path(directory)
        # Set the isolated home before importing runtime/secretstore singletons.
        os.environ["IAIOPS_HOME"] = str(root / "home")
        os.environ["IAIOPS_MASTER_PASSWORD"] = secrets.token_urlsafe(24)
        import paho.mqtt.client as mqtt

        from iaiops.connectors.sparkplug import transport
        from iaiops.core.runtime.config import TargetConfig
        from iaiops.core.runtime.connection import mqtt_tap_session
        from iaiops.core.runtime.secretstore import open_store
        from iaiops.core.runtime.session_factory import OTConnectionError, OTNoReadingError

        report["iaiops"] = importlib.metadata.version("iaiops")
        report["paho_mqtt"] = importlib.metadata.version("paho-mqtt")
        report["transport_sha256"] = hashlib.sha256(
            Path(transport.__file__).read_bytes()
        ).hexdigest()
        pki = create(root / "pki")
        password = secrets.token_urlsafe(20)
        store = open_store(use_cache=False)
        for name, value in [("valid", password), ("wrong-password", secrets.token_urlsafe(20))]:
            store = store.set(name, value)

        def broker(cert_name):
            folder = root / cert_name
            folder.mkdir(mode=0o700)
            for source, name in [
                (pki["lab-ca_cert"], "ca.crt"),
                (pki[cert_name + "_cert"], "server.crt"),
                (pki[cert_name + "_key"], "server.key"),
            ]:
                (folder / name).write_bytes(source.read_bytes())
            (folder / "passwords").write_text("labuser:" + password + "\n")
            (folder / "passwords").chmod(0o600)
            (folder / "lab.conf").write_text(
                "user mosquitto\nlistener 8883\nallow_anonymous false\n"
                "cafile /mosquitto/config/ca.crt\ncertfile /mosquitto/config/server.crt\n"
                "keyfile /mosquitto/config/server.key\nrequire_certificate true\n"
                "password_file /mosquitto/config/passwords\npersistence false\n"
            )
            with socket.socket() as sock:
                sock.bind(("127.0.0.1", 0))
                port = sock.getsockname()[1]
            name = f"iaiops-mqtt-tls-{os.getpid()}-{cert_name}"
            docker(
                "create",
                "--name",
                name,
                "--label",
                "io.iaiops.scope=mqtt-tls-lab",
                "--memory",
                "64m",
                "--cpus",
                "1",
                "-p",
                f"127.0.0.1:{port}:8883",
                "--entrypoint",
                "sh",
                IMAGE,
                "-c",
                "if ! test -f /mosquitto/config/passwords.converted; then "
                "mosquitto_passwd -U /mosquitto/config/passwords && "
                "touch /mosquitto/config/passwords.converted; fi; "
                "chown -R 1883:1883 /mosquitto/config && "
                "chmod 600 /mosquitto/config/server.key /mosquitto/config/passwords && "
                "exec mosquitto -c /mosquitto/config/lab.conf",
            )
            owned.append(name)
            docker("cp", str(folder) + "/.", name + ":/mosquitto/config")
            docker("start", name)

            def listening():
                try:
                    with socket.create_connection(("127.0.0.1", port), timeout=0.2):
                        return True
                except OSError:
                    return False

            eventually(listening)
            return name, port

        def target(port, **overrides):
            fields = dict(
                name="valid",
                protocol="mqtt",
                host="127.0.0.1",
                port=port,
                username="labuser",
                use_tls=True,
                ca_cert=str(pki["lab-ca_cert"]),
                client_cert=str(pki["client_cert"]),
                client_key=str(pki["client_key"]),
                stale_after_s=20,
                timeout_s=2,
                topic="iaiops-local-tls/#",
            )
            fields.update(overrides)
            return TargetConfig(**fields)

        try:
            name, port = broker("server")
            for case, config in [
                ("wrong_ca", target(port, ca_cert=str(pki["wrong-ca_cert"]))),
                ("missing_client_certificate", target(port, client_cert="", client_key="")),
                ("wrong_password", target(port, name="wrong-password")),
            ]:
                try:
                    with mqtt_tap_session(config):
                        raise AssertionError(case + " unexpectedly accepted")
                except (OTConnectionError, OSError) as exc:
                    report["checks"].append(
                        dict(case=case, passed=True, refusal=type(exc).__name__)
                    )
            for cert, case in [
                ("wrong-host", "hostname_mismatch"),
                ("expired", "expired_server_certificate"),
            ]:
                _, negative_port = broker(cert)
                try:
                    with mqtt_tap_session(target(negative_port)):
                        raise AssertionError(case + " unexpectedly accepted")
                except (OTConnectionError, OSError) as exc:
                    report["checks"].append(
                        dict(case=case, passed=True, refusal=type(exc).__name__)
                    )

            def start_publisher():
                client = mqtt.Client(mqtt.CallbackAPIVersion.VERSION2)
                client.username_pw_set("labuser", password)
                client.tls_set(
                    ca_certs=str(pki["lab-ca_cert"]),
                    certfile=str(pki["client_cert"]),
                    keyfile=str(pki["client_key"]),
                )
                client.connect("127.0.0.1", port)
                client.loop_start()
                eventually(client.is_connected)
                return client

            with mqtt_tap_session(target(port)) as reader:
                tap = reader.iaiops_uns_tap
                publisher = start_publisher()
                publisher.publish("iaiops-local-tls/value", b"42", qos=1).wait_for_publish(3)

                def read_value(value):
                    try:
                        return tap.read("iaiops-local-tls/value")[0] == value
                    except OTNoReadingError:
                        return False

                eventually(lambda: read_value(42))
                report["checks"].append(dict(case="trusted_mtls_and_password_read", passed=True))
                publisher.disconnect()
                publisher.loop_stop()
                publisher = None
                docker("stop", "-t", "2", name)
                eventually(lambda: not reader.is_connected())
                try:
                    tap.read("iaiops-local-tls/value")
                    raise AssertionError("Disconnected cache remained readable")
                except OTNoReadingError:
                    report["checks"].append(
                        dict(case="tls_disconnect_invalidates_cache", passed=True)
                    )
                docker("start", name)
                eventually(reader.is_connected)

                # Probe readiness only from reads: a prior value must never return.
                def ready_gap():
                    try:
                        tap.read("iaiops-local-tls/value")
                    except OTNoReadingError as exc:
                        return "Nothing has been published" in str(exc)
                    return False

                eventually(ready_gap)
                publisher = start_publisher()
                publisher.publish("iaiops-local-tls/value", b"43", qos=1).wait_for_publish(3)
                eventually(lambda: read_value(43))
                report["checks"].append(
                    dict(case="tls_reconnect_suback_and_fresh_read", passed=True)
                )
            report["status"] = "PASS"
        finally:
            if publisher:
                publisher.disconnect()
                publisher.loop_stop()
            for name in owned:
                label = docker(
                    "inspect", "--format", '{{index .Config.Labels "io.iaiops.scope"}}', name
                ).strip()
                if label != "mqtt-tls-lab":
                    raise RuntimeError("Refusing to remove an unowned container")
                docker("rm", "-f", name)
            report["cleanup"] = True
            with args.out.open("x") as stream:
                json.dump(report, stream, indent=2)
                stream.write("\n")


if __name__ == "__main__":
    main()
