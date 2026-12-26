"""Operator-run, local-only V1 RData conversion; raw files never enter the repo.

Requires optional pyreadr in the benchmark environment. Run only after reviewing
and accepting the dataset's current custom terms. This script does not download
or accept terms. The large faulty RData may require several GB of RAM.
"""

from __future__ import annotations

import argparse
import hashlib
import json
import os
from datetime import UTC, datetime, timedelta
from pathlib import Path


def file_receipt(path: Path, expected_md5: str) -> dict:
    md5 = hashlib.md5(usedforsecurity=False)  # official transfer checksum, not authentication
    sha = hashlib.sha256()
    size = 0
    with path.open("rb") as stream:
        for chunk in iter(lambda: stream.read(1024 * 1024), b""):
            size += len(chunk)
            if size > 1_100_000_000:
                raise ValueError("Source exceeds declared V1 file bound")
            md5.update(chunk)
            sha.update(chunk)
    if md5.hexdigest() != expected_md5:
        raise ValueError("Official source checksum mismatch: " + path.name)
    return {"name": path.name, "bytes": size, "md5": md5.hexdigest(), "sha256": sha.hexdigest()}


def selected_rows(frame, *, fault: int, run: int, column: str, reference: bool) -> list[dict]:
    required = {"faultNumber", "simulationRun", "sample", column}
    if not required <= set(frame.columns):
        raise ValueError("Missing exact declared columns; no automatic variable mapping")
    subset = frame.loc[
        (frame["faultNumber"] == fault) & (frame["simulationRun"] == run), ["sample", column]
    ]
    expected = 500 if reference else 960
    if len(subset) != expected or sorted(subset["sample"].tolist()) != list(range(1, expected + 1)):
        raise ValueError("Unexpected V1 run shape or sample numbering")
    subset = subset.sort_values("sample")
    epoch = datetime(2000, 1, 1 if reference else 3, tzinfo=UTC)
    rows = []
    for sample, value in subset.itertuples(index=False, name=None):
        elapsed = (int(sample) - 1) * 180
        rows.append(
            {
                "ts": (epoch + timedelta(seconds=elapsed)).isoformat(),
                "elapsed_s": elapsed,
                "quality": "good",
                "value": float(value),
            }
        )
    return rows


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--data-dir", type=Path, required=True)
    parser.add_argument("--out", type=Path, required=True)
    parser.add_argument("--column", required=True)
    parser.add_argument("--unit", required=True)
    parser.add_argument("--condition", required=True)
    parser.add_argument("--policy-revision", required=True)
    parser.add_argument("--reference-run", type=int, default=1)
    parser.add_argument("--evaluation-run", type=int, default=1)
    parser.add_argument("--memory-budget-mb", type=int, required=True)
    args = parser.parse_args()
    if args.memory_budget_mb < 8192:
        parser.error("Whole-file RData decoding requires an explicit >=8192 MB budget")
    if not 1 <= args.reference_run <= 500 or not 1 <= args.evaluation_run <= 500:
        parser.error("V1 run numbers are 1..500")
    import pyreadr  # optional conversion dependency, never imported into core

    manifest = json.loads(Path(__file__).with_name("source.json").read_text())
    receipts = []
    reference = None
    cases = []
    for file in manifest["files"]:
        path = args.data_dir / file["name"]
        receipts.append(file_receipt(path, file["official_md5"]))
        frames = pyreadr.read_r(str(path))
        if len(frames) != 1:
            raise ValueError("Expected one documented dataframe per source file")
        frame = next(iter(frames.values()))
        training = "Training" in file["name"]
        fault = 13 if "Faulty_" in file["name"] else 0
        run = args.reference_run if training else args.evaluation_run
        rows = selected_rows(frame, fault=fault, run=run, column=args.column, reference=training)
        group = file["doi"] + "#run=" + str(run) + "#fault=" + str(fault)
        if training:
            reference = {"source_group": group, "samples": rows}
        else:
            cases.append(
                {
                    "id": "normal" if fault == 0 else "IDV13",
                    "source_group": group,
                    "unit": args.unit,
                    "condition": args.condition,
                    "samples": rows,
                    "label": {
                        "event": fault != 0,
                        "onset_elapsed_s": 28800 if fault else None,
                        "by": "V1 simulation metadata + declared clock mapping",
                    },
                }
            )
        del rows, frame, frames
    data = {
        "schema": "iaiops.drift-dataset/v1",
        "reference": reference,
        "cases": cases,
        "policy": {
            "revision": args.policy_revision,
            "unit": args.unit,
            "condition": args.condition,
            "tag": args.column,
            "max_gap_s": 181,
            "stride_samples": 10,
            "alpha": 0.2,
            "cusum_k": 0.5,
            "cusum_h": 5,
            "ewma_limit": 3,
            "min_reference_samples": 100,
            "min_reference_span_s": 86400,
            "min_monitor_samples": 30,
        },
        "provenance": {
            "source": manifest,
            "files": receipts,
            "clock": "synthetic UTC; sample 1 = 0 elapsed seconds, then 180s steps",
            "onset_mapping_uncertainty_s": 180,
            "selection": "single declared channel/run per file; not full-dataset accuracy",
            "labels": "only scoring; never detector input",
        },
    }
    raw = (json.dumps(data, indent=2, allow_nan=False) + "\n").encode()
    if len(raw) > 8_000_000:
        raise ValueError("Normalized input exceeds bundle bound")
    fd = os.open(args.out, os.O_WRONLY | os.O_CREAT | os.O_EXCL, 0o600)
    with os.fdopen(fd, "wb") as stream:
        stream.write(raw)
    print(
        json.dumps(
            {
                "output": str(args.out),
                "sha256": hashlib.sha256(raw).hexdigest(),
                "raw_source_files": len(receipts),
                "scope": "simulation only",
            }
        )
    )


if __name__ == "__main__":
    main()
