"""Synthetic operator-run evidence checks; not a laboratory validity engine."""

from __future__ import annotations

import hashlib
import html
import io
import os
import uuid
import zipfile
from pathlib import Path

from iaiops.core.evaluation.lab_evidence import assess, contract, evaluator, loads
from iaiops.core.evaluation.lab_evidence.contract import LIMIT
from iaiops.core.governance.evidence import validate_output_path
from iaiops.core.readiness import diagnostic_export
from iaiops.core.readiness.diagnostic_export import json_bytes

ENTRIES = {"input.json", "results.json", "report.html", "audit-reference.json"}


def digest(raw: bytes) -> str:
    return hashlib.sha256(raw).hexdigest()


def render(report: dict) -> bytes:
    esc = lambda value: html.escape(str(value), quote=True)  # noqa: E731
    rows = []
    for row in report["runs"]:
        reasons = row["gaps"] + row["review_reasons"] + row["unknown"]
        cells = [
            row["run_id"],
            row["sample_id"],
            row["method_revision"],
            row["retest_of"] or "—",
            row["scientific_outcome"],
            row["technical_status"],
            "; ".join(reasons) or "—",
            "PENDING",
        ]
        rows.append("<tr>" + "".join(f"<td>{esc(c)}</td>" for c in cells) + "</tr>")
    return (
        """<!doctype html><html lang="en"><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<meta http-equiv="Content-Security-Policy" content="default-src 'none'; style-src 'unsafe-inline'">
<title>Laboratory result evidence — synthetic demo</title><style>
body{font:16px system-ui;color:#183b49;background:#f5f7f4;margin:30px}
h1{color:#087f82}table{border-collapse:collapse;width:100%;background:white}
th,td{padding:12px;text-align:left;border:1px solid #cbdad7;overflow-wrap:anywhere}
.notice{background:#f5e9d4;padding:16px}section{overflow:auto}</style>
<h1>Laboratory result evidence</h1><p class="notice">SYNTHETIC / OFFLINE / UNRELEASED DEMO.
No instrument, customer, human approval or scientific validation.</p>"""
        + f"<p>All {report['attempts_total']} declared attempts are retained.</p>"
        + "<section><table><thead><tr>"
        + "".join(
            f"<th>{v}</th>"
            for v in [
                "Run",
                "Sample",
                "Method",
                "Retest of",
                "Supplied scientific label",
                "Technical evidence",
                "Gaps / review",
                "Human review",
            ]
        )
        + "</tr></thead><tbody>"
        + "".join(rows)
        + "</tbody></table></section><ul>"
        + "".join(f"<li>{esc(v)}</li>" for v in report["limits"])
        + "</ul></html>"
    ).encode()


def source_hash() -> str:
    # Pin the complete assessment/render/serialization implementation, not only this wrapper.
    sources = {
        "demo": __file__,
        "contract": contract.__file__,
        "evaluator": evaluator.__file__,
        "api": Path(contract.__file__).with_name("__init__.py"),
        "serialization": diagnostic_export.__file__,
    }
    return digest(
        json_bytes({name: digest(Path(path).read_bytes()) for name, path in sources.items()})
    )


def export_bundle(path: Path, data: dict, engine) -> dict:
    """Audit is mandatory. Destination is exclusive; no external files are read."""
    report = assess(data)
    entries = {
        "input.json": json_bytes(data),
        "results.json": json_bytes(report),
        "report.html": render(report),
    }
    target = validate_output_path(path, suffixes=(".zip",))
    if target.exists():
        raise ValueError("Choose a new bundle path")
    receipt = {
        "input_sha256": digest(entries["input.json"]),
        "result_sha256": digest(entries["results.json"]),
        "mode": "synthetic_offline",
    }
    workflow = str(uuid.uuid4())
    if not engine.log(
        workflow_id=workflow,
        skill="lab_evidence_demo",
        tool="assess",
        origin="cli",
        risk_level="low",
        params={"input_sha256": receipt["input_sha256"]},
        result=receipt,
    ):
        raise ValueError("Mandatory audit failed; no bundle exported")
    rows = engine.query(workflow_id=workflow)
    if len(rows) != 1 or not rows[0].get("row_hash"):
        raise ValueError("Missing audit reference; no bundle exported")
    entries["audit-reference.json"] = json_bytes(
        {
            **receipt,
            "workflow_id": workflow,
            "audit_row": rows[0],
            "scope": "local pre-export assessment only; not approval",
        }
    )
    manifest = {
        "schema": "iaiops.lab-evidence-bundle/v1",
        "unsigned_inventory": True,
        "evaluator_sha256": source_hash(),
        "files": {
            name: {"sha256": digest(body), "bytes": len(body)} for name, body in entries.items()
        },
    }
    entries["manifest.json"] = json_bytes(manifest)
    if sum(map(len, entries.values())) > LIMIT:
        raise ValueError("Expanded bundle exceeds 8 MB")
    memory = io.BytesIO()
    with zipfile.ZipFile(memory, "w", compression=zipfile.ZIP_DEFLATED) as archive:
        for name, body in entries.items():
            info = zipfile.ZipInfo(name, date_time=(1980, 1, 1, 0, 0, 0))
            info.compress_type = zipfile.ZIP_DEFLATED
            archive.writestr(info, body)
    if len(memory.getvalue()) > LIMIT:
        raise ValueError("Archive exceeds 8 MB")
    fd = os.open(target, os.O_WRONLY | os.O_CREAT | os.O_EXCL, 0o600)
    with os.fdopen(fd, "wb") as stream:
        stream.write(memory.getvalue())
    return receipt


def replay(path: Path) -> dict:
    if path.stat().st_size > LIMIT:
        raise ValueError("Archive exceeds 8 MB")
    with zipfile.ZipFile(path) as archive:
        names = archive.namelist()
        if len(names) != 5 or set(names) != ENTRIES | {"manifest.json"}:
            raise ValueError("Unexpected or duplicate archive entries")
        if sum(info.file_size for info in archive.infolist()) > LIMIT:
            raise ValueError("Expanded archive exceeds 8 MB")
        entries = {name: archive.read(name) for name in names}
    manifest = loads(entries.pop("manifest.json"), "$.manifest")
    if (
        not isinstance(manifest, dict)
        or manifest.get("schema") != "iaiops.lab-evidence-bundle/v1"
        or manifest.get("unsigned_inventory") is not True
        or manifest.get("evaluator_sha256") != source_hash()
        or not isinstance(manifest.get("files"), dict)
        or set(manifest.get("files", {})) != ENTRIES
    ):
        raise ValueError("Incompatible evaluator or incomplete inventory")
    for name, body in entries.items():
        if manifest["files"][name] != {"sha256": digest(body), "bytes": len(body)}:
            raise ValueError("Evidence hash mismatch")
    report = assess(loads(entries["input.json"]))
    if json_bytes(report) != entries["results.json"] or render(report) != entries["report.html"]:
        raise ValueError("Evidence does not reproduce")
    receipt = loads(entries["audit-reference.json"], "$.audit_reference")
    if (
        not isinstance(receipt, dict)
        or receipt.get("input_sha256") != digest(entries["input.json"])
        or receipt.get("result_sha256") != digest(entries["results.json"])
    ):
        raise ValueError("Audit reference does not match payload")
    return report
