"""Evaluation-only evidence runner; installed iaiops modules are never replaced."""

from __future__ import annotations

import argparse
import hashlib
import importlib.metadata
import json
import os
import subprocess
import sys
import time
from pathlib import Path

EXPECTED_VERSION = "0.37.0"
BUNDLES = ("evaluation.zip", "pending.zip", "confirmed.zip")


def fingerprint(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def check(state, assets):
    receipt = json.loads((state / "complete.json").read_text())
    if receipt["runtime_version"] != EXPECTED_VERSION:
        raise ValueError("Unexpected runtime version")
    expected = {f"evidence/{name}" for name in BUNDLES} | {"run_demo.py", "dataset.json"}
    if set(receipt["sha256"]) != expected:
        raise ValueError("Incomplete evidence inventory")
    for name, digest in receipt["sha256"].items():
        target = state / name if name.startswith("evidence/") else assets / name
        if fingerprint(target) != digest:
            raise ValueError(f"Evidence changed: {name}")
    return receipt


def run(state, assets):
    if importlib.metadata.version("iaiops") != EXPECTED_VERSION:
        raise ValueError("Use the pinned official runtime version")
    if (state / "complete.json").exists():
        return check(state, assets)
    # The underlying runner refuses an existing/partial evidence directory.
    result = subprocess.run(
        [sys.executable, str(assets / "run_demo.py"), "--out-dir", str(state / "evidence")],
        check=True,
        capture_output=True,
        text=True,
        timeout=180,
        env={**os.environ, "IAIOPS_NO_EGRESS": "1", "OTEL_METRICS_EXPORTER": "none"},
    )
    receipt = {
        "schema": "iaiops.pr4-evaluation/v1",
        "runtime_version": EXPECTED_VERSION,
        "scope": "Synthetic offline data and scripted reviewer; no plant or human validation",
        "result": json.loads(result.stdout),
        "sha256": {
            **{f"evidence/{name}": fingerprint(state / "evidence" / name) for name in BUNDLES},
            **{name: fingerprint(assets / name) for name in ("run_demo.py", "dataset.json")},
        },
    }
    with (state / "complete.json").open("x") as stream:
        json.dump(receipt, stream, indent=2)
        stream.write("\n")
    return check(state, assets)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--check", action="store_true")
    parser.add_argument("--once", action="store_true")
    parser.add_argument("--state", type=Path, default=Path("/home/iaiops/.iaiops"))
    parser.add_argument("--assets", type=Path, default=Path(__file__).parent)
    args = parser.parse_args()
    receipt = check(args.state, args.assets) if args.check else run(args.state, args.assets)
    print(json.dumps(receipt, sort_keys=True), flush=True)
    if not args.check and not args.once:
        while True:
            time.sleep(3600)


if __name__ == "__main__":
    main()
