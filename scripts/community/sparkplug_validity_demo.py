"""Replay synthetic protobufs through UnsTap; no broker, hardware or TCK claim."""

from __future__ import annotations

import argparse
import json
from pathlib import Path
from types import SimpleNamespace
from unittest.mock import patch

from iaiops.connectors.sparkplug import sparkplug_b_pb2 as pb
from iaiops.connectors.sparkplug.tap import UnsTap
from iaiops.core.runtime.session_factory import OTNoReadingError


def frame(value=None, *, historical=False, name="Temperature", alias=1):
    payload = pb.Payload()
    if value is not None:
        metric = payload.metrics.add()
        metric.name, metric.alias, metric.datatype = name, alias, 9
        metric.float_value = value
        metric.timestamp = 1_700_000_000_000 if historical else 1_800_000_000_000
        metric.is_historical = historical
    return payload.SerializeToString()


def run():
    clock = [100.0]
    tap = UnsTap(object(), SimpleNamespace(name="synthetic", stale_after_s=10))
    rows = []
    ref = "lab/node/device:Temperature"

    def send(kind, data):
        suffix = "/device" if kind.startswith("D") else ""
        tap.on_message(f"spBv1.0/lab/{kind}/node{suffix}", data)

    def observe(case, expected, expected_value=None, reference=ref):
        try:
            value = tap.read(reference)[0]
            state, reason = "readable", ""
        except OTNoReadingError as exc:
            value, state, reason = None, "refused", str(exc)
        if state != expected or value != expected_value:
            raise RuntimeError(f"Unexpected observation for {case}: {state}, {value}")
        rows.append(dict(case=case, reference=reference, state=state, value=value, reason=reason))

    # Only the monotonic clock is controlled. Decoder/cache/refusal code is real.
    with patch("iaiops.connectors.sparkplug.tap.time.monotonic", side_effect=lambda: clock[0]):
        send("NBIRTH", frame())
        send("DBIRTH", frame(22))
        observe("birth-current", "readable", 22)
        clock[0] = 109
        send("DDATA", frame(5, historical=True))
        observe("historical-does-not-replace-live", "readable", 22)
        clock[0] = 111
        observe("historical-does-not-refresh-expiry", "refused")
        send("DDATA", frame(24))
        observe("new-live-sample", "readable", 24)
        send("NDEATH", frame())
        observe("parent-death-invalidates-child", "refused")
        send("NBIRTH", frame())
        observe("node-rebirth-does-not-revive-old-child-cache", "refused")
        send("DBIRTH", frame(30, name="Pressure", alias=2))
        observe("removed-metric-is-not-current", "refused")
        observe("new-metric-after-rebirth", "readable", 30, "lab/node/device:Pressure")
    return {
        "scope": "Synthetic offline protobuf replay with controlled monotonic clock",
        "stale_after_s": 10,
        "site_semantics": "unconfirmed; refusal means no usable observation, not device failure",
        "cases": rows,
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--out", type=Path, required=True)
    args = parser.parse_args()
    result = run()
    # Exclusive creation protects existing evidence on reruns.
    with args.out.open("x") as stream:
        json.dump(result, stream, indent=2)
        stream.write("\n")
    print(f"{len(result['cases'])} validity cases passed; no device-health conclusion")


if __name__ == "__main__":
    main()
