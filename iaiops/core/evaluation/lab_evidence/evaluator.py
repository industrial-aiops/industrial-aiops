"""Pure synthetic evidence assessment; supplied labels never become approvals."""

from __future__ import annotations

import csv
import hashlib
import io
import math
from collections import Counter

from .contract import KINDS, clock, loads, validate_fixture


def digest(raw: bytes) -> str:
    return hashlib.sha256(raw).hexdigest()


def assess(data: object) -> dict:
    """Check only declared synthetic context; retain every supplied result label."""
    validate_fixture(data)
    declared_by = data["declared_by"]
    qc_revision = data["qc_policy_revision"]
    max_age = data["max_snapshot_age_s"]
    runs = data["runs"]
    results = []
    retry_clock_basis = {}
    for run in runs:
        run_id, sample, method = (run[key] for key in ("run_id", "sample_id", "method_revision"))
        outcome, qc = run["scientific_outcome"], run["method_qc"]
        start, end = clock(run["start"]), clock(run["end"])
        previous = run.get("retest_of")
        gaps, review, unknown = [], [], []
        if not run["clock_verified"]:
            unknown.append("source_clock_unverified")
        if previous is not None and not retry_clock_basis[previous]:
            unknown.append("retry_clock_basis_unverified")
        retry_clock_basis[run_id] = run["clock_verified"] and (
            previous is None or retry_clock_basis[previous]
        )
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
        found, source_rows = set(), []
        for entry in attachments:
            kind = entry["kind"]
            found.add(kind)
            content = entry["content"]
            expected = entry["sha256"]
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
                    reader = csv.DictReader(io.StringIO(content), strict=True)
                    if reader.fieldnames != ["elapsed_s", "signal_au"]:
                        raise ValueError("Unexpected synthetic trace header")
                    points = []
                    for row in reader:
                        if set(row) != {"elapsed_s", "signal_au"}:
                            raise ValueError("Unexpected trace columns")
                        points.append((float(row["elapsed_s"]), float(row["signal_au"])))
                    if (
                        not points
                        or points[0][0] < 0
                        or any(not math.isfinite(v) for point in points for v in point)
                        or any(b[0] <= a[0] for a, b in zip(points, points[1:]))
                    ):
                        raise ValueError("Invalid synthetic trace")
                else:
                    document = loads(content)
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
                    if isinstance(document, dict) and set(document) - set(expected_fields):
                        raise ValueError("Unsupported synthetic attachment field")
                    if not isinstance(document, dict) or any(
                        type(document.get(k)) is not type(v) or document.get(k) != v
                        for k, v in expected_fields.items()
                    ):
                        gaps.append(f"{kind}:content_declaration_mismatch")
            except (ValueError, KeyError, TypeError, csv.Error, OverflowError):
                gaps.append(f"{kind}:unreadable_fixture_content")
            source_rows.append({"kind": kind, "declared_sha256": expected, "sha256": actual})
        gaps.extend(f"{kind}:missing" for kind in sorted(KINDS - found))
        events = run["context_events"]
        associations = []
        for event in events:
            event_id = event["id"]
            event_start, event_end = clock(event["start"]), clock(event["end"])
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
                "instrument_id": run["instrument_id"],
                "clock_basis": "declared_common_timeline_unverified"
                if run["clock_verified"]
                else "unknown",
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
