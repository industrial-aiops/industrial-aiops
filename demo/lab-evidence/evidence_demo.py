"""Synthetic operator-run evidence checks; not a laboratory validity engine."""

from __future__ import annotations

import csv
import hashlib
import html
import io
import json
import math
import os
import re
import uuid
import zipfile
from collections import Counter
from datetime import datetime
from pathlib import Path

from iaiops.core.governance.evidence import validate_output_path
from iaiops.core.readiness.diagnostic_export import json_bytes

LIMIT = 8_000_000
KINDS = {"raw_curve", "result_export", "method_record", "qc_record"}
OUTCOMES = {"positive", "negative", "inconclusive", "not_measured"}
ENTRIES = {"input.json", "results.json", "report.html", "audit-reference.json"}


def digest(raw: bytes) -> str:
    return hashlib.sha256(raw).hexdigest()


def clock(value: str) -> datetime:
    result = datetime.fromisoformat(value)
    if result.tzinfo is None or result.utcoffset() is None:
        raise ValueError("Timezone-aware clocks required")
    return result


def text(value: object) -> str:
    if not isinstance(value, str) or not value or len(value) > 512:
        raise ValueError("Nonempty bounded declaration required")
    return value


def assess(data: dict) -> dict:
    """Check only declared synthetic context; retain every supplied result label."""
    if not isinstance(data, dict) or data.get("schema") != "iaiops.lab-fixture/v1":
        raise ValueError("Unsupported fixture schema")
    if data.get("synthetic") is not True:
        raise ValueError("This demonstration accepts synthetic fixtures only")
    declared_by = text(data["declared_by"])
    qc_revision = text(data["qc_policy_revision"])
    max_age = data["max_snapshot_age_s"]
    if type(max_age) is not int or not 0 < max_age <= 86400:
        raise ValueError("Declare a bounded snapshot-age policy")
    runs = data["runs"]
    if not isinstance(runs, list) or not 1 <= len(runs) <= 100:
        raise ValueError("Require 1..100 authoritative run attempts")
    if len(json_bytes(data)) > LIMIT:
        raise ValueError("Fixture exceeds 8 MB")
    seen: dict[str, dict] = {}
    results = []
    for run in runs:
        run_id = text(run["run_id"])
        sample = text(run["sample_id"])
        method = text(run["method_revision"])
        text(run["instrument_id"])
        if run_id in seen:
            raise ValueError("Duplicate run identity")
        outcome = run["scientific_outcome"]
        if outcome not in OUTCOMES:
            raise ValueError("Unsupported supplied scientific label")
        start, end = clock(run["start"]), clock(run["end"])
        if start >= end:
            raise ValueError("Invalid run window")
        previous = run.get("retest_of")
        if previous:
            if previous not in seen or seen[previous]["sample_id"] != sample:
                raise ValueError("Retry requires an earlier attempt for the same sample")
            if clock(seen[previous]["end"]) > start:
                raise ValueError("Retry cannot precede its original attempt")
        qc = run["method_qc"]
        if qc not in {"accepted", "rejected", "not_provided"}:
            raise ValueError("Unsupported supplied method QC state")
        if type(run["clock_verified"]) is not bool:
            raise ValueError("Declare whether source clocks are verified")
        gaps, review, unknown = [], [], []
        if not run["clock_verified"]:
            unknown.append("source_clock_unverified")
        if qc == "not_provided":
            unknown.append("method_qc_not_provided")
        if qc == "rejected":
            review.append("supplied_method_qc_rejected")
        snapshot = clock(run["snapshot_at"])
        age = (end - snapshot).total_seconds()
        if age < 0:
            unknown.append("snapshot_after_run_end")
        elif age > max_age:
            gaps.append("snapshot_stale")
        attachments = run["attachments"]
        if not isinstance(attachments, list) or len(attachments) > len(KINDS):
            raise ValueError("Bounded attachment list required")
        found, source_rows = set(), []
        for entry in attachments:
            kind = entry["kind"]
            if kind not in KINDS or kind in found:
                raise ValueError("Unexpected or duplicate attachment kind")
            found.add(kind)
            content = entry["content"]
            if not isinstance(content, str):
                raise ValueError("Fixture attachments must be embedded text")
            expected = entry["sha256"]
            if not isinstance(expected, str) or not re.fullmatch(r"[0-9a-f]{64}", expected):
                raise ValueError("Invalid declared SHA-256")
            if not content.strip():
                gaps.append(f"{kind}:empty")
            actual = digest(content.encode())
            if actual != expected:
                gaps.append(f"{kind}:hash_mismatch")
            if entry["run_id"] != run_id or entry["sample_id"] != sample:
                gaps.append(f"{kind}:identity_mismatch")
            if entry["method_revision"] != method:
                gaps.append(f"{kind}:method_revision_mismatch")
            # Narrow synthetic formats only; this is not an instrument parser.
            try:
                if kind == "raw_curve":
                    reader = csv.DictReader(io.StringIO(content))
                    if reader.fieldnames != ["elapsed_s", "signal_au"]:
                        raise ValueError("Unexpected synthetic trace header")
                    points = [(float(r["elapsed_s"]), float(r["signal_au"])) for r in reader]
                    if (
                        not points
                        or any(not math.isfinite(v) for point in points for v in point)
                        or any(b[0] <= a[0] for a, b in zip(points, points[1:]))
                    ):
                        raise ValueError("Invalid synthetic trace")
                else:
                    document = json.loads(content)
                    expected_fields = {
                        "run_id": run_id,
                        "sample_id": sample,
                        "method_revision": method,
                        "synthetic": True,
                    }
                    if kind == "result_export":
                        expected_fields["scientific_outcome"] = outcome
                    if kind == "qc_record":
                        expected_fields.update(method_qc=qc, qc_policy_revision=qc_revision)
                    if not isinstance(document, dict) or any(
                        document.get(k) != v for k, v in expected_fields.items()
                    ):
                        gaps.append(f"{kind}:content_declaration_mismatch")
            except (ValueError, KeyError, TypeError):
                gaps.append(f"{kind}:unreadable_fixture_content")
            source_rows.append({"kind": kind, "declared_sha256": expected, "sha256": actual})
        gaps.extend(f"{kind}:missing" for kind in sorted(KINDS - found))
        events = run["context_events"]
        if not isinstance(events, list) or len(events) > 20:
            raise ValueError("Bounded context-event list required")
        associations = []
        for event in events:
            event_id = text(event["id"])
            text(event["observation"])
            event_start, event_end = clock(event["start"]), clock(event["end"])
            if event_start >= event_end:
                raise ValueError("Invalid context-event window")
            if not run["clock_verified"]:
                associations.append({"event_id": event_id, "relationship": "unknown_clock_basis"})
            elif event_start < end and event_end > start:
                review.append("context_event_overlap")
                associations.append({"event_id": event_id, "relationship": "time_overlap_only"})
        status = (
            "INDETERMINATE"
            if unknown
            else "GAPS"
            if gaps
            else ("REVIEW_REQUIRED" if review else "COMPLETE")
        )
        results.append(
            {
                "run_id": run_id,
                "sample_id": sample,
                "method_revision": method,
                "retest_of": previous,
                "scientific_outcome": outcome,
                "scientific_label_source": "fixture_author_declaration_unverified",
                "method_qc": qc,
                "technical_status": status,
                "gaps": gaps,
                "review_reasons": sorted(set(review)),
                "unknown": unknown,
                "source_inventory": source_rows,
                "context_associations": associations,
                "human_review": "PENDING",
                "release_approval": "NOT_GRANTED",
                "training_authorization": "NOT_GRANTED",
            }
        )
        seen[run_id] = run
    return {
        "schema": "iaiops.lab-evidence-result/v1",
        "mode": "synthetic_offline",
        "declared_by": declared_by,
        "qc_policy_revision": qc_revision,
        "attempts_total": len(runs),
        "status_counts": dict(Counter(r["technical_status"] for r in results)),
        "runs": results,
        "limits": [
            "Technical completeness is not scientific validity or release approval.",
            "All supplied labels/QC and identity mapping are unverified fixture declarations.",
            "Context overlap is not causation. Missing evidence is not a negative result.",
            "Unsigned hashes support reproduction, not authenticity or custody.",
        ],
    }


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
    return digest(Path(__file__).read_bytes())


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
    manifest = json.loads(entries.pop("manifest.json"))
    if (
        manifest.get("schema") != "iaiops.lab-evidence-bundle/v1"
        or manifest.get("unsigned_inventory") is not True
        or manifest.get("evaluator_sha256") != source_hash()
        or set(manifest.get("files", {})) != ENTRIES
    ):
        raise ValueError("Incompatible evaluator or incomplete inventory")
    for name, body in entries.items():
        if manifest["files"][name] != {"sha256": digest(body), "bytes": len(body)}:
            raise ValueError("Evidence hash mismatch")
    report = assess(json.loads(entries["input.json"]))
    if json_bytes(report) != entries["results.json"] or render(report) != entries["report.html"]:
        raise ValueError("Evidence does not reproduce")
    receipt = json.loads(entries["audit-reference.json"])
    if receipt.get("input_sha256") != digest(entries["input.json"]) or receipt.get(
        "result_sha256"
    ) != digest(entries["results.json"]):
        raise ValueError("Audit reference does not match payload")
    return report
