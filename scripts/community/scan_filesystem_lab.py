"""Test held scan-export code on an explicitly supplied disposable mount.

Run with the installed #284 candidate environment, not released iaiops/main.
Never formats, mounts, or deletes a device. All files live in owned temp dirs.
The interruption is at an instrumented process boundary, not a power-loss test.
"""

from __future__ import annotations

import argparse
import json
import os
import stat
import subprocess
import sys
import tempfile
import time
from datetime import UTC, datetime
from pathlib import Path


def exercise(mount, home, report):
    from iaiops.core.discovery.scan_contract import ScanContractError, load_and_validate
    from iaiops.core.discovery.scan_export import export_scan

    from iaiops.core.discovery.types import HostResult, ScanPlan, ScanResult
    from iaiops.core.sink.scan_store import save_scan

    def record(case, **fields):
        report["checks"].append({"case": case, **fields})

    with tempfile.TemporaryDirectory(prefix="iaiops-fs-lab-", dir=mount) as directory:
        target = Path(directory)
        source = target / "link-source"
        source.write_text("synthetic fixture")
        try:
            os.link(source, target / "link-target")
            raise RuntimeError("This fallback probe requires a filesystem without hard links")
        except OSError as exc:
            import errno

            if exc.errno not in {errno.EPERM, errno.EOPNOTSUPP, errno.ENOTSUP}:
                raise
            record("hardlink_probe", unsupported=True, errno=exc.errno)
        scan = ScanResult(
            plan=ScanPlan(
                site="Synthetic FAT acceptance", hosts=("192.0.2.7",), stages=("L0_passive",)
            ),
            hosts=(HostResult(ip="192.0.2.7"),),
            started_at="2026-12-29T08:00:00+00:00",
            finished_at="2026-12-29T08:00:01+00:00",
            stage_status={"L0_passive": "success"},
            attempted_hosts=("192.0.2.7",),
        )
        db = home / "synthetic.db"
        scan_id = save_scan(scan, db)
        first, second = target / "first.json", target / "second.json"
        export_scan(scan_id, first, db=db)
        export_scan(scan_id, second, db=db)
        one, two = load_and_validate(first), load_and_validate(second)
        assert one["subject_sha256"] == two["subject_sha256"]
        assert not list(target.glob(".scan-evidence-*"))
        record(
            "export_validate_repeat",
            passed=True,
            subject_sha256=one["subject_sha256"],
            mode=oct(stat.S_IMODE(first.stat().st_mode)),
        )
        before = first.read_bytes()
        try:
            export_scan(scan_id, first, db=db)
            raise AssertionError("Existing output was overwritten")
        except FileExistsError:
            assert first.read_bytes() == before
        record("existing_output_refused", passed=True)
        export_scan(scan_id, first, db=db, overwrite=True)
        load_and_validate(first)
        record("explicit_overwrite", passed=True)
        interrupted, marker = target / "interrupted.json", home / "replace-ready"
        code = """import sys,time
from pathlib import Path
from iaiops.core.discovery import scan_export
original=scan_export.os.replace
def pause(src,dst):
 if Path(dst).name=='interrupted.json':
  Path(sys.argv[4]).write_text('ready')
  time.sleep(60)
 return original(src,dst)
scan_export.os.replace=pause
scan_export.export_scan(sys.argv[1],Path(sys.argv[2]),db=Path(sys.argv[3]))
"""
        process = subprocess.Popen(
            [sys.executable, "-c", code, scan_id, str(interrupted), str(db), str(marker)],
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE,
            cwd=home,
        )
        try:
            deadline = time.monotonic() + 8
            while not marker.exists() and process.poll() is None and time.monotonic() < deadline:
                time.sleep(0.03)
        finally:
            if process.poll() is None:
                process.kill()
            _, errors = process.communicate(timeout=3)
        assert marker.exists(), f"Child did not reach reservation boundary: {errors.decode()}"
        try:
            load_and_validate(interrupted)
            raise AssertionError("Incomplete file accepted")
        except (ScanContractError, OSError):
            pass
        assert interrupted.stat().st_size == 0
        orphans = len(list(target.glob(".scan-evidence-*")))
        assert orphans == 1
        record("interrupted_file_refused", passed=True, visible_bytes=0, orphan_temp_files=orphans)
        try:
            export_scan(scan_id, interrupted, db=db)
            raise AssertionError("Placeholder overwritten without explicit consent")
        except FileExistsError:
            pass
        export_scan(scan_id, interrupted, db=db, overwrite=True)
        load_and_validate(interrupted)
        record("explicit_retry_after_interruption", passed=True)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--mountpoint", type=Path, required=True)
    parser.add_argument("--out", type=Path, required=True)
    parser.add_argument("--execute", action="store_true")
    parser.add_argument("--lab-ack", action="store_true")
    args = parser.parse_args()
    if not args.execute or not args.lab_ack or not os.path.ismount(args.mountpoint):
        parser.error("Requires --execute --lab-ack and an existing disposable filesystem mount")
    report = {"status": "ERROR", "executed_at_utc": datetime.now(UTC).isoformat(), "checks": []}
    with args.out.open("x") as output:
        try:
            with tempfile.TemporaryDirectory(prefix="iaiops-fs-home-") as directory:
                os.environ["IAIOPS_HOME"] = directory
                exercise(args.mountpoint, Path(directory), report)
            report["status"] = "PASS_WITH_DOCUMENTED_INTERRUPTION_LIMIT"
        finally:
            output.write(json.dumps(report, indent=2) + "\n")


if __name__ == "__main__":
    main()
