"""A tap session cannot advertise readiness before broker subscription acceptance."""

import threading
from types import SimpleNamespace

import pytest

from iaiops.core.runtime.config import TargetConfig
from iaiops.core.runtime.connection import _subscribe_tap
from iaiops.core.runtime.session_factory import OTConnectionError, OTNoReadingError


class Client:
    on_subscribe = None

    def __init__(self, *, codes=(0,), ack=True, rc=0, mid=17):
        self.codes, self.ack, self.rc, self.mid = codes, ack, rc, mid
        self.ready = threading.Event()
        self.timer = None

    def is_connected(self):
        return True

    def subscribe(self, topic):
        def accept():
            self.ready.set()
            if self.on_subscribe:
                self.on_subscribe(self, None, self.mid, self.codes, None)

        if self.ack:
            self.timer = threading.Timer(0.03, accept)
            self.timer.start()
        return self.rc, 17


def target():
    return TargetConfig(
        name="test",
        protocol="mqtt",
        host="localhost",
        topic="line/#",
        stale_after_s=3,
        timeout_s=0.1,
    )


def test_waits_for_subscription_before_one_shot_publish():
    client = Client()
    try:
        _subscribe_tap(client, target())
        assert client.ready.is_set(), "one-shot publish would be lost before subscription exists"
        client.on_message(None, None, SimpleNamespace(topic="line/run", payload=b"42"))
        assert client.iaiops_uns_tap.read("line/run")[0] == 42
    finally:
        client.timer.join()


@pytest.mark.parametrize(
    "options",
    [
        {"codes": (128,)},
        {"codes": ()},
        {"ack": False},
        {"rc": 4, "ack": False},
        {"mid": 18},
    ],
)
def test_refuses_denied_missing_failed_or_wrong_ack(options):
    client = Client(**options)
    try:
        with pytest.raises(OTConnectionError):
            _subscribe_tap(client, target())
    finally:
        if client.timer:
            client.timer.join()


def test_connack_timeout_never_sends_subscribe():
    client = Client()
    client.is_connected = lambda: False
    with pytest.raises(OTConnectionError, match="connection.*acknowledged"):
        _subscribe_tap(client, target())
    assert client.timer is None


def test_ack_arriving_before_subscribe_returns_is_not_lost():
    client = Client()

    def subscribe(topic):
        client.on_subscribe(client, None, 17, (0,), None)
        return 0, 17

    client.subscribe = subscribe
    _subscribe_tap(client, target())
    client.on_connect(client, None, None, 0, None)
    client.on_message(None, None, SimpleNamespace(topic="line/run", payload=b"43"))
    assert client.iaiops_uns_tap.read("line/run")[0] == 43


def test_disconnect_drops_fresh_cache_and_requires_new_observation_after_suback():
    client = Client()
    _subscribe_tap(client, target())
    client.timer.join()
    message = SimpleNamespace(topic="line/run", payload=b"42")
    client.on_message(None, None, message)
    assert client.iaiops_uns_tap.read("line/run")[0] == 42
    client.on_disconnect(client, None, None, 1, None)
    with pytest.raises(OTNoReadingError, match="subscription unavailable"):
        client.iaiops_uns_tap.read("line/run")
    client.on_connect(client, None, None, 0, None)
    # A publish before the new matching SUBACK cannot repopulate the cache.
    client.on_message(None, None, message)
    with pytest.raises(OTNoReadingError, match="subscription unavailable"):
        client.iaiops_uns_tap.read("line/run")
    client.timer.join()
    with pytest.raises(OTNoReadingError, match="Nothing has been published"):
        client.iaiops_uns_tap.read("line/run")
    client.on_message(None, None, SimpleNamespace(topic="line/run", payload=b"44"))
    assert client.iaiops_uns_tap.read("line/run")[0] == 44


@pytest.mark.parametrize("codes,mid", [((128,), 17), ((), 17), ((0,), 18)])
def test_reconnect_denied_empty_or_wrong_mid_cannot_restore_readiness(codes, mid):
    client = Client()
    _subscribe_tap(client, target())
    client.timer.join()
    client.on_disconnect(client, None, None, 1, None)
    client.codes, client.mid = codes, mid
    client.on_connect(client, None, None, 0, None)
    client.timer.join()
    client.on_message(None, None, SimpleNamespace(topic="line/run", payload=b"42"))
    with pytest.raises(OTNoReadingError, match="subscription unavailable"):
        client.iaiops_uns_tap.read("line/run")


def test_reconnect_subscribe_error_remains_a_gap():
    client = Client()
    _subscribe_tap(client, target())
    client.timer.join()
    client.rc, client.ack = 4, False
    client.on_disconnect(client, None, None, 1, None)
    client.on_connect(client, None, None, 0, None)
    with pytest.raises(OTNoReadingError, match="subscription unavailable"):
        client.iaiops_uns_tap.read("line/run")


def test_initial_disconnect_race_does_not_claim_readiness():
    client = Client()

    def subscribe(topic):
        client.on_disconnect(client, None, None, 1, None)
        client.on_subscribe(client, None, 17, (0,), None)
        return 0, 17

    client.subscribe = subscribe
    with pytest.raises(OTConnectionError, match="connection changed"):
        _subscribe_tap(client, target())


def test_initial_retained_message_immediately_after_suback_is_preserved():
    client = Client()

    def subscribe(topic):
        client.on_subscribe(client, None, 17, (0,), None)
        client.on_message(None, None, SimpleNamespace(topic="line/run", payload=b"42"))
        return 0, 17

    client.subscribe = subscribe
    _subscribe_tap(client, target())
    assert client.iaiops_uns_tap.read("line/run")[0] == 42


def test_existing_callbacks_are_preserved_during_reconnect():
    client = Client()
    called = []
    client.on_connect = lambda *args: called.append("connect")
    client.on_disconnect = lambda *args: called.append("disconnect")
    client.on_subscribe = lambda *args: called.append("subscribe")
    _subscribe_tap(client, target())
    client.timer.join()
    client.on_disconnect(client, None, None, 1, None)
    client.on_connect(client, None, None, 0, None)
    client.timer.join()
    assert called == ["disconnect", "connect", "subscribe"]


def test_disconnect_cannot_be_undone_by_an_inflight_message():
    from iaiops.connectors.sparkplug.tap import UnsTap

    tap = UnsTap(object(), target())
    entered, release, invalidated = (threading.Event() for _ in range(3))
    original_record = tap._record

    def blocked_record(topic, payload):
        entered.set()
        assert release.wait(2)
        original_record(topic, payload)

    tap._record = blocked_record
    writer = threading.Thread(target=tap.on_message, args=("line/run", b"42"))

    def invalidate():
        tap.suspend_subscription("fixture disconnect")
        invalidated.set()

    invalidator = threading.Thread(target=invalidate)
    writer.start()
    try:
        assert entered.wait(1)
        invalidator.start()
        invalidated.wait(0.05)
    finally:
        release.set()
        writer.join(2)
        if invalidator.ident is not None:
            invalidator.join(2)
    assert not writer.is_alive() and not invalidator.is_alive()
    tap.resume_subscription()
    with pytest.raises(OTNoReadingError, match="Nothing has been published"):
        tap.read("line/run")
