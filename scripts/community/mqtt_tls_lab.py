"""Owned loopback Mosquitto mTLS/auth/reconnect test with no OT device traffic."""

from __future__ import annotations

import hashlib
import importlib.metadata
import os
import secrets
import socket
import ssl
import tempfile
import time
from contextlib import contextmanager
from pathlib import Path

from local_lab import DockerLab, arguments, docker, receipt, require
from local_pki_fixture import create

IMAGE = "eclipse-mosquitto@sha256:75d6662dee52c947dc9dd9c29f1d8d7ffef78ddaf38001caa09755681e8bbc98"
TOPIC = "iaiops-local-tls/value"
# OpenSSL's chain errors differ depending on whether the broker sent its root.
VERIFY_CODES = {
    "wrong_ca": {19, 20, 21},
    "hostname_mismatch": {62, 64},
    "expired_server_certificate": {10},
}
BROKER_REASONS = {
    "missing_client_certificate": "peer did not return a certificate",
    "wrong_password": "not authorised",
}


def eventually(predicate, timeout=12):
    deadline = time.monotonic() + timeout
    while time.monotonic() < deadline:
        if predicate():
            return
        time.sleep(0.05)
    raise RuntimeError("Bounded MQTT observation timed out")


def broker(lab, root, pki, cert_name, password):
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
    # Restart must expose the same port for the existing reader.
    with socket.socket() as sock:
        sock.bind(("127.0.0.1", 0))
        port = sock.getsockname()[1]
    container = docker(
        "create",
        *lab.labels,
        "--memory",
        "64m",
        "--cpus",
        "1",
        "-p",
        f"127.0.0.1:{port}:8883",
        "--entrypoint",
        "sh",
        IMAGE,
        "-ec",
        "if ! test -f /mosquitto/config/passwords.converted; then "
        "mosquitto_passwd -U /mosquitto/config/passwords; "
        "touch /mosquitto/config/passwords.converted; fi; "
        "chown -R 1883:1883 /mosquitto/config; "
        "chmod 600 /mosquitto/config/server.key /mosquitto/config/passwords; "
        "exec mosquitto -c /mosquitto/config/lab.conf",
    ).strip()
    docker("cp", str(folder) + "/.", container + ":/mosquitto/config")
    docker("start", container)

    def listening():
        try:
            with socket.create_connection(("127.0.0.1", port), timeout=0.2):
                return True
        except OSError:
            return False

    eventually(listening)
    return container, port


def expect_refusal(case, session, container):
    """Require the intended refusal. The session translates exceptions in its body."""
    from iaiops.core.runtime.session_factory import OTConnectionError

    reason = BROKER_REASONS.get(case)
    before = docker("logs", container).count(reason) if reason else 0
    entered = False
    try:
        with session:
            entered = True
    except OTConnectionError as exc:
        if entered:
            raise
        if reason:
            # Paho may surface a rejected login as a CONNACK timeout. Require a
            # matching new broker diagnostic from this isolated test as well.
            eventually(lambda: docker("logs", container).count(reason) > before, timeout=3)
            evidence = {"broker_refusal": reason}
        else:
            cause = exc.__cause__
            if not isinstance(cause, ssl.SSLCertVerificationError):
                raise
            require(cause.verify_code in VERIFY_CODES[case], f"Unexpected TLS failure for {case}")
            evidence = {"tls_verify_code": cause.verify_code}
        return {"case": case, "passed": True, **evidence}
    raise RuntimeError(f"{case} unexpectedly accepted")


@contextmanager
def publisher(port, pki, password):
    import paho.mqtt.client as mqtt

    client = mqtt.Client(mqtt.CallbackAPIVersion.VERSION2)
    client.username_pw_set("labuser", password)
    client.tls_set(
        ca_certs=str(pki["lab-ca_cert"]),
        certfile=str(pki["client_cert"]),
        keyfile=str(pki["client_key"]),
    )
    try:
        client.connect("127.0.0.1", port)
        client.loop_start()
        eventually(client.is_connected)
        yield client
    finally:
        try:
            client.disconnect()
        finally:
            client.loop_stop()


def run(root, lab, report):
    # The encrypted store binds its paths at import time.
    home = root / "home"
    os.environ["IAIOPS_HOME"] = str(home)
    os.environ["IAIOPS_MASTER_PASSWORD"] = secrets.token_urlsafe(24)
    os.environ["PYTHON_DOTENV_DISABLED"] = "1"
    from iaiops.connectors.sparkplug import transport
    from iaiops.core.runtime.config import TargetConfig
    from iaiops.core.runtime.connection import mqtt_tap_session
    from iaiops.core.runtime.secretstore import SECRETS_FILE, open_store
    from iaiops.core.runtime.session_factory import OTNoReadingError

    require(SECRETS_FILE.parent.resolve() == home.resolve(), "Secret store is outside the lab")
    report["iaiops"] = importlib.metadata.version("iaiops")
    report["paho_mqtt"] = importlib.metadata.version("paho-mqtt")
    report["transport_sha256"] = hashlib.sha256(Path(transport.__file__).read_bytes()).hexdigest()
    pki = create(root / "pki")
    password = secrets.token_urlsafe(20)
    store = open_store(use_cache=False)
    for name, value in [("valid", password), ("wrong-password", secrets.token_urlsafe(20))]:
        store = store.set(name, value)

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

    container, port = broker(lab, root, pki, "server", password)
    checks = report["checks"]
    for case, config in [
        ("wrong_ca", target(port, ca_cert=str(pki["wrong-ca_cert"]))),
        ("missing_client_certificate", target(port, client_cert="", client_key="")),
        ("wrong_password", target(port, name="wrong-password")),
    ]:
        checks.append(expect_refusal(case, mqtt_tap_session(config), container))
    for cert, case in [
        ("wrong-host", "hostname_mismatch"),
        ("expired", "expired_server_certificate"),
    ]:
        negative, other_port = broker(lab, root, pki, cert, password)
        checks.append(expect_refusal(case, mqtt_tap_session(target(other_port)), negative))

    with mqtt_tap_session(target(port)) as reader:
        tap = reader.iaiops_uns_tap

        def publish_and_read(value):
            def read_value():
                try:
                    return tap.read(TOPIC)[0] == value
                except OTNoReadingError:
                    return False

            with publisher(port, pki, password) as client:
                info = client.publish(TOPIC, str(value), qos=1)
                info.wait_for_publish(3)
                require(info.is_published(), "QoS 1 publication was not acknowledged")
                eventually(read_value)

        publish_and_read(42)
        checks.append(dict(case="trusted_mtls_and_password_read", passed=True))
        docker("stop", "--time", "2", container)
        eventually(lambda: not reader.is_connected())
        try:
            tap.read(TOPIC)
        except OTNoReadingError as exc:
            require("broker disconnected" in str(exc), "Expected a disconnect gap")
        else:
            raise RuntimeError("Disconnected cache remained readable")
        checks.append(dict(case="tls_disconnect_invalidates_cache", passed=True))
        docker("start", container)
        eventually(reader.is_connected)

        def ready_gap():
            try:
                tap.read(TOPIC)
            except OTNoReadingError as exc:
                return "Nothing has been published" in str(exc)
            raise RuntimeError("A previous value survived reconnect before fresh publication")

        eventually(ready_gap)
        publish_and_read(43)
        checks.append(dict(case="tls_reconnect_suback_and_fresh_read", passed=True))


def main():
    args = arguments(__doc__)
    with (
        receipt(args.out, broker_image=IMAGE) as report,
        tempfile.TemporaryDirectory(prefix="iaiops-mqtt-tls-") as directory,
        DockerLab("mqtt-tls-lab", report) as lab,
    ):
        run(Path(directory), lab, report)


if __name__ == "__main__":
    main()
