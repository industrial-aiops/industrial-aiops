"""Create a synthetic evidence delivery in isolated state; no device or network."""

from __future__ import annotations

import argparse
import json
import os
import sys
import zipfile
from pathlib import Path

from evidence_demo import export_bundle, replay

from iaiops.core.evaluation.lab_evidence import ContractError, loads
from iaiops.core.governance.audit import AuditEngine


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--out-dir", type=Path)
    parser.add_argument("--replay", type=Path)
    args = parser.parse_args()
    if bool(args.out_dir) == bool(args.replay):
        parser.error("Choose --out-dir NEW_DIR or --replay BUNDLE")
    if args.replay:
        result = replay(args.replay)
        print(json.dumps({"reproduced": True, "attempts": result["attempts_total"]}))
        return
    if args.out_dir.exists():
        parser.error("Choose a NEW output directory; existing evidence is never overwritten")
    args.out_dir.mkdir(parents=True, mode=0o700)
    data = loads(Path(__file__).with_name("fixture.json").read_bytes())
    engine = AuditEngine(args.out_dir / "isolated-audit.db")
    export_bundle(args.out_dir / "evidence.zip", data, engine)
    report = replay(args.out_dir / "evidence.zip")
    # These are convenience copies; replay verifies the copies inside the ZIP.
    with zipfile.ZipFile(args.out_dir / "evidence.zip") as archive:
        for name in ["report.html", "results.json"]:
            target = args.out_dir / name
            fd = os.open(
                target,
                os.O_WRONLY | os.O_CREAT | os.O_EXCL,
                0o600,
            )
            with os.fdopen(fd, "wb") as stream:
                stream.write(archive.read(name))
    chain = engine.verify_chain()
    if not chain["ok"]:
        raise ValueError("Local audit chain verification failed")
    print(
        json.dumps(
            {
                "mode": "synthetic_offline",
                "attempts": report["attempts_total"],
                "counts": report["status_counts"],
                "audit_chain": chain,
                "replay": "passed",
                "real_customer_validation": "NOT RUN",
            },
            indent=2,
        )
    )


if __name__ == "__main__":
    try:
        main()
    except ContractError as error:
        print(json.dumps({"error": error.as_dict()}), file=sys.stderr)
        raise SystemExit(2) from None
