"""Common controls for explicitly requested, disposable local acceptance runs."""

from __future__ import annotations

import argparse
import json
import secrets
import subprocess
from contextlib import contextmanager
from datetime import UTC, datetime
from pathlib import Path

FACTORY_IMAGE = (
    "ghcr.io/industrial-aiops/iaiops@"
    "sha256:37543749590665e3897be8235a3e4b05dae3559eb66fa4c89203635bd5f81be4"
)


def arguments(description: str, *, filesystem: bool = False) -> argparse.Namespace:
    parser = argparse.ArgumentParser(description=description)
    parser.add_argument("--out", type=Path, required=True)
    parser.add_argument("--execute", action="store_true")
    parser.add_argument("--lab-ack", action="store_true")
    if filesystem:
        parser.add_argument("--mountpoint", type=Path, required=True)
    args = parser.parse_args()
    if not args.execute or not args.lab_ack:
        parser.error("Requires --execute --lab-ack for owned disposable lab resources")
    if filesystem:
        args.mountpoint = args.mountpoint.resolve(strict=True)
        if not args.mountpoint.is_mount() or args.mountpoint == args.mountpoint.parent:
            parser.error("Provide a separate, disposable filesystem mount")
    return args


@contextmanager
def receipt(path: Path, **metadata):
    """Reserve before side effects. Publish PASS only after cleanup has finished."""
    report = dict(executed_at_utc=datetime.now(UTC).isoformat(), checks=[], **metadata)
    with path.open("x", encoding="utf-8") as stream:
        try:
            yield report
            require(report["checks"], "No acceptance checks ran")
            require(
                all(item.get("passed") is True for item in report["checks"]),
                "One or more acceptance checks did not pass",
            )
        except BaseException as exc:
            # A client exception may include credentials, endpoint details or operator paths.
            report["error_type"] = type(exc).__name__
            report["status"] = "ERROR"
            raise
        else:
            report.setdefault("status", "PASS")
        finally:
            json.dump(report, stream, indent=2)
            stream.write("\n")


def require(condition, message: str) -> None:
    """Acceptance checks must also run under python -O."""
    if not condition:
        raise RuntimeError(message)


def docker(*args: str) -> str:
    return subprocess.check_output(
        ["docker", *args],
        text=True,
        stderr=subprocess.STDOUT if args[0] == "logs" else subprocess.PIPE,
        timeout=45,
    )


class DockerLab:
    """The unique label limits teardown to resources created for this invocation."""

    def __init__(self, scope: str, report: dict):
        self.report = report
        self.name = f"iaiops-{scope}-{secrets.token_hex(8)}"
        self.labels = (
            "--label",
            f"io.iaiops.scope={scope}",
            "--label",
            f"io.iaiops.run={self.name}",
        )

    def _remaining(self, kind):
        flags = {"container": ("-a", "--no-trunc"), "network": ("--no-trunc",)}.get(kind, ())
        return docker(
            kind, "ls", "-q", *flags, "--filter", f"label=io.iaiops.run={self.name}"
        ).split()

    def __enter__(self):
        self.report["cleanup"] = False
        return self

    def __exit__(self, exc_type, exc, traceback):
        # Even a timed-out CLI invocation may leave a running container. Remove it
        # before the network or volume it holds, including anonymous image volumes.
        failed = []
        for kind in ("container", "network", "volume"):
            try:
                for resource in self._remaining(kind):
                    try:
                        options = ("--force", "--volumes") if kind == "container" else ()
                        docker(kind, "rm", *options, resource)
                    except (OSError, subprocess.SubprocessError):
                        # --rm may have won the race. Confirm absence below.
                        continue
                if self._remaining(kind):
                    failed.append(kind)
            except (OSError, subprocess.SubprocessError):
                failed.append(kind)
        if failed:
            self.report["cleanup_failed"] = failed
            error = f"Could not verify removal of {', '.join(failed)} for {self.name}"
            if exc is not None:
                exc.add_note(error)
                return
            raise RuntimeError(error)
        self.report["cleanup"] = True
