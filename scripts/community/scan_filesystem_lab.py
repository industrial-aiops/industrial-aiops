"""Test held scan-export code on a disposable mount with the installed #284 candidate.

The driver never formats or mounts a device. Its child pauses immediately before
replacement so that the parent can test a controlled process kill.
"""

from __future__ import annotations

import errno
import hashlib
import os
import signal
import stat
import subprocess
import sys
import tempfile
import time
from pathlib import Path

from local_lab import arguments, receipt, require

CHILD = """
import sys, time
from pathlib import Path
from iaiops.core.discovery import scan_export

scan_id, target, database, marker = sys.argv[1:]
original = scan_export.os.replace

def pause(src, dst):
    if Path(dst) == Path(target):
        Path(marker).touch(exist_ok=False)
        time.sleep(60)
    return original(src, dst)

scan_export.os.replace = pause
scan_export.export_scan(scan_id, Path(target), db=Path(database))
"""


def interrupt(scan_id, destination, db):
    marker = db.parent / "replace-ready"
    with subprocess.Popen(
        [sys.executable, "-c", CHILD, scan_id, str(destination), str(db), str(marker)],
        stdout=subprocess.DEVNULL,
        stderr=subprocess.PIPE,
        cwd=db.parent,
    ) as process:
        try:
            deadline = time.monotonic() + 8
            while not marker.exists() and process.poll() is None and time.monotonic() < deadline:
                time.sleep(0.03)
        finally:
            if process.poll() is None:
                process.kill()
            _, errors = process.communicate(timeout=3)
    require(marker.is_file(), f"Child did not reach reservation boundary: {errors.decode()}")
    if os.name == "posix":
        require(process.returncode == -signal.SIGKILL, "Child exited before controlled kill")


def exercise(target, home, report):
    from iaiops.core.discovery import scan_contract, scan_export
    from iaiops.core.discovery.types import HostResult, ScanPlan, ScanResult
    from iaiops.core.sink.scan_store import save_scan

    report["source_sha256"] = {
        module.__name__: hashlib.sha256(Path(module.__file__).read_bytes()).hexdigest()
        for module in (scan_contract, scan_export)
    }
    checks = report["checks"]
    source = target / "link-source"
    source.write_text("synthetic fixture")
    try:
        os.link(source, target / "link-target")
    except OSError as exc:
        if exc.errno not in {errno.EPERM, errno.EOPNOTSUPP, errno.ENOTSUP}:
            raise
        checks.append(dict(case="hardlink_probe", passed=True, unsupported=True, errno=exc.errno))
    else:
        raise RuntimeError("This fallback probe requires a filesystem without hard links")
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

    def export(destination, *, overwrite=False):
        scan_export.export_scan(scan_id, destination, db=db, overwrite=overwrite)
        return scan_contract.load_and_validate(destination)["subject_sha256"]

    def require_no_clobber(destination):
        before = destination.read_bytes()
        try:
            scan_export.export_scan(scan_id, destination, db=db)
        except FileExistsError:
            require(destination.read_bytes() == before, "Refused export changed its target")
        else:
            raise RuntimeError("Existing output was overwritten without explicit consent")

    first = target / "first.json"
    digest = export(first)
    require(export(target / "second.json") == digest, "Repeated export changed its subject")
    require_no_clobber(first)
    require(export(first, overwrite=True) == digest, "Overwrite changed its subject")
    require(not list(target.glob(".scan-evidence-*")), "Ordinary export leaked temporary files")
    checks.extend(
        [
            dict(
                case="export_validate_repeat",
                passed=True,
                subject_sha256=digest,
                mode=oct(stat.S_IMODE(first.stat().st_mode)),
            ),
            dict(case="existing_output_refused", passed=True),
            dict(case="explicit_overwrite", passed=True),
        ]
    )

    interrupted = target / "interrupted.json"
    interrupt(scan_id, interrupted, db)
    require(interrupted.read_bytes() == b"", "Expected an empty reservation")
    try:
        scan_contract.load_and_validate(interrupted)
    except scan_contract.ScanContractError:
        pass
    else:
        raise RuntimeError("Incomplete file accepted")
    orphans = list(target.glob(".scan-evidence-*"))
    require(len(orphans) == 1, "Unexpected number of interrupted temporary files")
    checks.append(
        dict(
            case="interrupted_file_refused",
            passed=True,
            visible_bytes=0,
            orphan_temp_files=len(orphans),
        )
    )
    require_no_clobber(interrupted)
    require(export(interrupted, overwrite=True) == digest, "Retry changed its subject")
    require(list(target.glob(".scan-evidence-*")) == orphans, "Retry leaked temporary files")
    checks.append(dict(case="explicit_retry_after_interruption", passed=True))


def main():
    args = arguments(__doc__, filesystem=True)
    with receipt(args.out) as report:
        with (
            tempfile.TemporaryDirectory(prefix="iaiops-fs-home-") as home,
            tempfile.TemporaryDirectory(prefix="iaiops-fs-lab-", dir=args.mountpoint) as directory,
        ):
            os.environ["IAIOPS_HOME"] = home
            exercise(Path(directory), Path(home), report)
        report["cleanup"] = True
        report["status"] = "PASS_WITH_DOCUMENTED_INTERRUPTION_LIMIT"


if __name__ == "__main__":
    main()
