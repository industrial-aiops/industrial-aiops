"""Offline deterministic shift brief with mandatory audit."""

from __future__ import annotations

import hashlib
import json
import os
from pathlib import Path

import typer

from iaiops.cli._common import _emit, cli_errors
from iaiops.cli.diagnostic_card import _read
from iaiops.core.governance.evidence import validate_output_path
from iaiops.core.reporting.shift import render


@cli_errors
def shift_brief_cmd(
    source: Path = typer.Option(..., "--input"),
    out: Path = typer.Option(..., "--out"),
) -> None:
    """Render supplied replay evidence as self-contained HTML; no device calls."""
    from iaiops.core.governance.audit import get_engine

    raw = _read(source)
    html = render(json.loads(raw))
    receipt = {
        "input_sha256": hashlib.sha256(raw).hexdigest(),
        "html_sha256": hashlib.sha256(html).hexdigest(),
        "bytes": len(html),
    }
    if not get_engine().log(
        skill="shift_brief",
        tool="render",
        origin="cli",
        risk_level="low",
        params={"input_sha256": receipt["input_sha256"]},
        result=receipt,
    ):
        raise ValueError("Shift brief audit failed; no HTML exported")
    target = validate_output_path(out, suffixes=(".html",))
    fd = os.open(target, os.O_WRONLY | os.O_CREAT | os.O_EXCL, 0o600)
    with os.fdopen(fd, "wb") as stream:
        stream.write(html)
    _emit(receipt)
