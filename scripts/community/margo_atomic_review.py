"""Build isolated original/fixed source trees for the Symphony #92 review."""

from __future__ import annotations

import argparse
import io
import json
import subprocess
import tarfile
from pathlib import Path

BASE = "932ef320b6491da3ec484cf4aa2d69900dbb4445"
FIX = "ea0170ab0509cfca00461f1a46f64da1e0108e10"
DEPENDENCY = "64d7a7433e304f1694b2f72d9bf3af288de5e368"
TEST = "api/pkg/apis/v1alpha1/managers/margo/bundle_concurrency_test.go"
CASE = "TestBundleReplacementNeverAppearsMissingToPoller"


def extract(source, revision, target):
    data = subprocess.check_output(["git", "-C", str(source), "archive", revision], timeout=60)
    target.mkdir()
    with tarfile.open(fileobj=io.BytesIO(data)) as archive:
        archive.extractall(target, filter="data")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--source", type=Path, required=True)
    parser.add_argument("--sandbox-source", type=Path, required=True)
    parser.add_argument("--out", type=Path, required=True)
    parser.add_argument("--execute", action="store_true")
    args = parser.parse_args()
    if args.out.exists():
        parser.error("Choose an unused output directory")
    args.out.mkdir(parents=True)
    report = dict(base=BASE, fix=FIX, sandbox=DEPENDENCY, status="prepared", runs=[])
    try:
        dependency = args.out / "sandbox"
        extract(args.sandbox_source, DEPENDENCY, dependency)
        toolchain = subprocess.check_output(["go", "version"], text=True).strip()
        report["toolchain"] = toolchain
        if args.execute and "go1.25.10 " not in toolchain:
            raise ValueError("Use the declared Go 1.25.10 toolchain for comparable receipts")
        test_source = subprocess.check_output(
            ["git", "-C", str(args.source), "show", f"{FIX}:{TEST}"], timeout=30
        )
        for label, revision in [("original", BASE), ("fixed", FIX)]:
            target = args.out / label
            extract(args.source, revision, target)
            (target / TEST).write_bytes(test_source)
            api = target / "api"
            modfile = api / "review.mod"
            modfile.write_bytes((api / "go.mod").read_bytes())
            (api / "review.sum").write_bytes((api / "go.sum").read_bytes())
            subprocess.run(
                [
                    "go",
                    "mod",
                    "edit",
                    "-modfile=review.mod",
                    f"-replace=github.com/margo/sandbox={dependency.resolve()}",
                ],
                cwd=api,
                check=True,
            )
            commands = [
                [
                    "go",
                    "test",
                    "-modfile=review.mod",
                    "-race",
                    "-count=1",
                    "-run",
                    f"^{CASE}$",
                    "./pkg/apis/v1alpha1/managers/margo",
                ]
            ]
            if label == "fixed":
                commands += [
                    [
                        "go",
                        "test",
                        "-modfile=review.mod",
                        "-race",
                        "-count=25",
                        "./pkg/apis/v1alpha1/managers/margo",
                    ],
                    ["go", "vet", "-modfile=review.mod", "./pkg/apis/v1alpha1/managers/margo"],
                ]
            for index, command in enumerate(commands):
                entry = dict(label=label, command=command, status="not_run")
                report["runs"].append(entry)
                if not args.execute:
                    continue
                result = subprocess.run(command, cwd=api, capture_output=True, timeout=900)
                (args.out / f"{label}-{index}.log").write_bytes(result.stdout + result.stderr)
                entry["returncode"] = result.returncode
                if label == "original":
                    expected = b"poller observed version 1 during replacement, want 5"
                    if result.returncode == 0 or expected not in result.stdout + result.stderr:
                        raise RuntimeError(
                            "Original run did not reproduce the specific version regression"
                        )
                    entry["status"] = "expected_regression_reproduced"
                else:
                    if result.returncode:
                        raise RuntimeError("Fixed source check failed; inspect its local log")
                    entry["status"] = "passed"
        if args.execute:
            report["status"] = "memory_provider_review_passed_not_live_device"
    except KeyboardInterrupt:
        report["status"] = "interrupted"
        raise
    except Exception as exc:
        report["status"] = "blocked"
        report["error_type"] = type(exc).__name__
        raise
    finally:
        (args.out / "review.json").write_text(json.dumps(report, indent=2) + "\n")
    print(report["status"])


if __name__ == "__main__":
    main()
