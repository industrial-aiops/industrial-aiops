"""MQTT (Sparkplug B / UNS) transport: paho build + error translation (from connection.py).

The assembled ``mqtt_session`` lives in :mod:`iaiops.core.runtime.connection`
(via :func:`iaiops.core.runtime.session_factory.make_session`); tests keep
monkeypatching ``connection._build_mqtt_client``.
"""

from __future__ import annotations

from typing import Any

from iaiops.core.runtime.config import TargetConfig
from iaiops.core.runtime.session_factory import OTConnectionError


def _mqtt_port(target: TargetConfig) -> int:
    """Effective broker port: explicit, else 8883 with TLS / 1883 without."""
    return target.port or (8883 if target.use_tls else 1883)


def _build_mqtt_client(target: TargetConfig) -> Any:
    """Construct (but do not connect) a paho-mqtt Client for ``target``.

    Module-level so tests can monkeypatch it. paho-mqtt is pure Python. TLS and
    username/password (password from the encrypted store) are applied here.
    """
    try:
        import paho.mqtt.client as mqtt
    except ImportError as exc:  # pragma: no cover — exercised only without paho
        raise OTConnectionError(
            "The 'paho-mqtt' package is not installed. Install the "
            "MQTT/Sparkplug connector: 'pip install iaiops[sparkplug]'."
        ) from exc

    if not target.host:
        raise OTConnectionError(
            f"MQTT endpoint '{target.name}' has no broker host. Add 'host: <broker>' "
            f"(or 'broker:') to its config entry.",
            endpoint=target.name,
            protocol="mqtt",
        )
    client = mqtt.Client(mqtt.CallbackAPIVersion.VERSION2)
    if target.username:
        client.username_pw_set(target.username, target.password() or None)
    # TLS: enabled by use_tls or by any cert path. A CA bundle verifies the broker;
    # a client cert+key give mutual auth. With none, tls_set() uses the system trust
    # store (server-auth only) — unchanged from before.
    if target.use_tls or target.ca_cert or target.client_cert:
        tls_kwargs: dict[str, str] = {}
        if target.ca_cert:
            tls_kwargs["ca_certs"] = target.ca_cert
        if target.client_cert and target.client_key:
            tls_kwargs["certfile"] = target.client_cert
            tls_kwargs["keyfile"] = target.client_key
        client.tls_set(**tls_kwargs)
    return client


def _connect_mqtt(client: Any, target: TargetConfig) -> None:
    """Connect to the broker and start the network loop."""
    client.connect(target.host, _mqtt_port(target))
    client.loop_start()


def _subscribe_ready(client: Any, target: TargetConfig) -> None:
    """Wait for CONNACK and matching successful SUBACK, within one timeout.

    A TCP connection and an enqueued SUBSCRIBE are not an active subscription.
    Register the callback before sending; the ACK may arrive before subscribe returns.
    """
    import threading
    import time

    deadline = time.monotonic() + target.timeout_s
    while not client.is_connected():
        if time.monotonic() >= deadline:
            raise OTConnectionError("MQTT connection was not acknowledged before timeout")
        time.sleep(min(0.01, max(0, deadline - time.monotonic())))
    condition = threading.Condition()
    acknowledgements: dict[int, Any] = {}
    previous = client.on_subscribe

    def accepted(_client, _userdata, mid, codes, _properties=None):
        with condition:
            acknowledgements[mid] = codes
            condition.notify_all()

    client.on_subscribe = accepted
    try:
        rc, mid = client.subscribe(str(target.topic or "#"))
        if rc != 0 or mid is None:
            raise OTConnectionError("MQTT subscribe request failed")
        with condition:
            if not condition.wait_for(
                lambda: mid in acknowledgements,
                timeout=max(0, deadline - time.monotonic()),
            ):
                raise OTConnectionError("MQTT subscription SUBACK timed out")
            codes = acknowledgements[mid]
        if not codes or any(getattr(code, "value", code) >= 128 for code in codes):
            raise OTConnectionError("MQTT broker denied subscription")
    finally:
        client.on_subscribe = previous


def _subscribe_tap_ready(client: Any, target: TargetConfig, tap: Any) -> None:
    """Keep tap readiness valid across clean-session broker reconnects.

    Initial SUBACK may be waited for by the caller. Reconnect callbacks execute
    on paho's network thread and must handle SUBACK asynchronously instead.
    """
    import threading

    lock = threading.RLock()
    state: dict[str, Any] = {"epoch": 0, "mid": None, "acks": {}}
    previous_disconnect = getattr(client, "on_disconnect", None)
    previous_connect = getattr(client, "on_connect", None)
    previous_subscribe = client.on_subscribe

    def finish():
        mid = state["mid"]
        if mid is None or mid not in state["acks"]:
            return
        codes = state["acks"][mid]
        if codes and all(getattr(code, "value", code) < 128 for code in codes):
            tap.resume_subscription()
        else:
            tap.suspend_subscription("broker denied the reconnect subscription")

    def disconnected(*args):
        with lock:
            state["epoch"] += 1
            state["mid"] = None
            state["acks"].clear()
            tap.suspend_subscription("broker disconnected")
        if previous_disconnect:
            previous_disconnect(*args)

    def subscribed(_client, _userdata, mid, codes, properties=None):
        with lock:
            # Retain a bounded early ACK: some clients deliver it before the
            # subscribe call has returned its MID.
            if len(state["acks"]) < 8 or mid == state["mid"]:
                state["acks"][mid] = codes
            finish()
        if previous_subscribe:
            previous_subscribe(_client, _userdata, mid, codes, properties)

    def connected(*args):
        with lock:
            epoch = state["epoch"]
            state["mid"] = None
            state["acks"].clear()
            tap.suspend_subscription("waiting for reconnect subscription acknowledgement")
        try:
            rc, mid = client.subscribe(str(target.topic or "#"))
        except Exception:  # callback failure must leave reads unavailable
            tap.suspend_subscription("reconnect subscribe request failed")
        else:
            with lock:
                if epoch == state["epoch"] and rc == 0 and mid is not None:
                    state["mid"] = mid
                    finish()
        if previous_connect:
            previous_connect(*args)

    client.on_disconnect = disconnected
    # The session does not expose this new tap until initial SUBACK succeeds.
    # Preserve messages delivered immediately after SUBACK, before the waiting
    # caller wakes up (notably retained plain-MQTT observations).
    _subscribe_ready(client, target)
    with lock:
        if state["epoch"] != 0 or not client.is_connected():
            raise OTConnectionError("MQTT connection changed during initial subscription")
        client.on_connect = connected
        client.on_subscribe = subscribed
        tap.resume_subscription()


def _close_mqtt(client: Any) -> None:
    """Stop the network loop and disconnect (best-effort teardown)."""
    client.loop_stop()
    client.disconnect()


def _translate_mqtt(exc: Exception, target: TargetConfig) -> OTConnectionError:
    """Map a paho-mqtt exception to a teaching ``OTConnectionError``."""
    detail = str(exc).strip()[:200]
    endpoint = f"{target.host}:{_mqtt_port(target)}"
    return OTConnectionError(
        f"MQTT operation on '{target.name}' ({endpoint}) failed: {detail}. Check the "
        f"broker host/port, TLS/credentials, and that the broker is reachable. Point "
        f"at a local mosquitto broker to test.",
        endpoint=endpoint,
        protocol="mqtt",
    )


__all__ = ["_build_mqtt_client", "_close_mqtt", "_connect_mqtt", "_translate_mqtt"]
