"""Pinned independent Tahu bytes through main's decoder/cache; no live transport."""

import base64
import hashlib
import json
from pathlib import Path
from types import SimpleNamespace

import pytest

from iaiops.connectors.sparkplug.tap import UnsTap
from iaiops.core.runtime.session_factory import OTNoReadingError

DATA = Path(__file__).parent / "data/tahu-interop"


@pytest.fixture
def replay(monkeypatch):
    manifest = json.loads((DATA / "provenance.json").read_text())
    raw = (DATA / "fixture.json").read_bytes()
    assert hashlib.sha256(raw).hexdigest() == manifest["fixture_sha256"]
    fixture = json.loads(raw)
    clock = [100.0]
    monkeypatch.setattr("iaiops.connectors.sparkplug.tap.time.monotonic", lambda: clock[0])
    tap = UnsTap(object(), SimpleNamespace(name="tahu-fixture", stale_after_s=10))

    def send(kind, key, device=False):
        topic = f"spBv1.0/fixture/{kind}/node" + ("/device" if device else "")
        tap.on_message(topic, base64.b64decode(fixture[key]))

    send("NBIRTH", "birth")
    send("DBIRTH", "device_birth", True)
    return tap, send, clock


@pytest.mark.parametrize(
    "metric,value", [("Count", -7), ("Running", True), ("Label", "pump-a"), ("Power", 12.5)]
)
def test_independent_tahu_device_datatypes(replay, metric, value):
    tap, _, _ = replay
    observed = tap.read(f"fixture/node/device:{metric}")[0]
    assert observed == value
    assert type(observed) is type(value)


def test_alias_history_preserves_value_and_freshness(replay):
    tap, send, clock = replay
    ref = "fixture/node/device:Power"
    send("DDATA", "device_data", True)
    before = tap.read(ref)
    assert before[0] == 13.5
    clock[0] = 109
    send("DDATA", "device_history", True)
    assert tap.read(ref) == before
    clock[0] = 111
    with pytest.raises(OTNoReadingError, match="stale_after_s"):
        tap.read(ref)


def test_device_death_rebirth_parent_death_and_alias_replacement(replay):
    tap, send, _ = replay
    device = "fixture/node/device:Power"
    send("DDEATH", "device_death", True)
    with pytest.raises(OTNoReadingError, match="DEAD"):
        tap.read(device)
    assert tap.read("fixture/node:Power")[0] == 42.0
    send("DBIRTH", "device_birth", True)
    assert tap.read(device)[0] == 12.5
    send("NDEATH", "death")
    with pytest.raises(OTNoReadingError, match="DEAD"):
        tap.read(device)
    send("DBIRTH", "device_birth", True)
    with pytest.raises(OTNoReadingError, match="DEAD"):
        tap.read(device)
    send("NBIRTH", "rebirth")
    for old in [device, "fixture/node:Power"]:
        with pytest.raises(OTNoReadingError):
            tap.read(old)
    assert tap.read("fixture/node:Energy")[0] == 44.0
