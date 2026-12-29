"""Prepare a single-case replay view; never infer PV/SP/OP or alarm events."""

from __future__ import annotations

import argparse
import json
import os
from pathlib import Path

from iaiops.core.evaluation.drift import ENGINE_FIELDS


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--input", type=Path, required=True)
    parser.add_argument("--case", required=True)
    parser.add_argument(
        "--by", required=True, help="Declared simulation scope, not authenticated identity"
    )
    parser.add_argument("--out", type=Path, required=True)
    args = parser.parse_args()
    if args.input.stat().st_size > 8_000_000:
        raise ValueError("Input exceeds 8 MB")
    data = json.loads(args.input.read_bytes())
    cases = [c for c in data["cases"] if c["id"] == args.case]
    if len(cases) != 1:
        raise ValueError("Select one exact case id")
    rows = cases[0]["samples"]
    policy = data["policy"]
    brief = {
        "schema": "iaiops.shift-input/v1",
        "context": (
            "TEP V1 simulation; synthetic UTC sample clocks, "
            "not wall-clock observations; no plant mapping"
        ),
        "declared_by": args.by,
        "window": {"start": rows[0]["ts"], "end": rows[-1]["ts"]},
        "max_gap_s": policy["max_gap_s"],
        "drift": {
            **{k: v for k, v in policy.items() if k in ENGINE_FIELDS | {"unit", "condition"}},
            "reference": data["reference"]["samples"],
            "samples": rows,
        },
        "loops": [],
        # Absence deliberately remains missing; no synthetic alarm log is substituted.
    }
    raw = (json.dumps(brief, indent=2, allow_nan=False) + "\n").encode()
    fd = os.open(args.out, os.O_WRONLY | os.O_CREAT | os.O_EXCL, 0o600)
    with os.fdopen(fd, "wb") as stream:
        stream.write(raw)


if __name__ == "__main__":
    main()
