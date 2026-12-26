"""Assess a local SEAPATH textfile observation; never infer physical device health."""

from __future__ import annotations

import argparse
import hashlib
import json
import math
import time
from pathlib import Path


def classify(text, age, max_age):
    if not all(math.isfinite(x) for x in [age, max_age]) or max_age <= 0:
        raise ValueError("Use finite times and a positive operator-declared maximum age")
    if age < 0:
        return "unknown_clock", "The source file timestamp is in the future"
    if age > max_age:
        return "stale", "An old success flag cannot establish current collection"
    values = []
    for line in text.splitlines():
        parts = line.split()
        if parts and parts[0] == "seapath_lvm_collect_success":
            if len(parts) != 2:
                return "unknown_format", "Unexpected success-metric format"
            try:
                values.append(float(parts[1]))
            except ValueError:
                return "unknown_format", "Non-numeric collection-success metric"
    if len(values) != 1 or values[0] not in [0, 1]:
        return "unknown_format", "Missing, duplicated or invalid collection-success metric"
    if values[0] == 0:
        return "collection_failed", "The latest collection failed; equipment health is unconfirmed"
    return "fresh_observation", "Collection reported success within the declared age limit"


def inspect(path, max_age, now):
    try:
        before = path.stat()
        raw = path.read_bytes()
        after = path.stat()
    except OSError as exc:
        return dict(state="unavailable", reason=type(exc).__name__)

    def identity(value):
        return value.st_dev, value.st_ino, value.st_size, value.st_mtime_ns

    if identity(before) != identity(after):
        return dict(
            state="unknown_race", reason="File changed while being read; collect another receipt"
        )
    try:
        state, reason = classify(raw.decode("utf-8"), now - after.st_mtime, max_age)
    except UnicodeError:
        return dict(state="unknown_format", reason="Metrics file is not UTF-8")
    return dict(
        state=state,
        reason=reason,
        age_s=now - after.st_mtime,
        source_mtime_unix=after.st_mtime,
        sha256=hashlib.sha256(raw).hexdigest(),
    )


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--metrics", type=Path, required=True)
    parser.add_argument("--max-age-s", type=float, required=True)
    parser.add_argument("--out", type=Path, required=True)
    args = parser.parse_args()
    if not math.isfinite(args.max_age_s) or args.max_age_s <= 0:
        parser.error("Declare a finite, positive age limit for the real timer")
    result = inspect(args.metrics, args.max_age_s, time.time())
    result.update(
        scope="Run on the source host, not on a copied file with changed timestamps",
        max_age_s=args.max_age_s,
        equipment_health="unconfirmed",
    )
    with args.out.open("x") as stream:
        json.dump(result, stream, indent=2)
        stream.write("\n")
    print(result["state"])


if __name__ == "__main__":
    main()
