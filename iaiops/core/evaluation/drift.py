"""Frozen, causal assessment-grid evaluation; simulated labels never enter detection."""

from __future__ import annotations

from iaiops.core.brain.drift import slow_drift
from iaiops.core.evaluation.pdm import digest, number, text
from iaiops.core.readiness.diagnostic import timestamp

MAX_WORK = 100_000
ENGINE_FIELDS = {
    "tag",
    "max_gap_s",
    "lower",
    "upper",
    "alpha",
    "cusum_k",
    "cusum_h",
    "ewma_limit",
    "min_reference_samples",
    "min_reference_span_s",
    "min_monitor_samples",
}


def evaluate(data: dict) -> dict:
    """Score predeclared simulation runs on a frozen assessment grid.

    Onset delay is not predictive lead. A signal already active before the fault
    is a false alert, not a detection credited at the injection time. Warmup and
    missing evidence abstain; missed/abstained faults remain in recall denominator.
    """
    if not isinstance(data, dict) or data.get("schema") != "iaiops.drift-dataset/v1":
        raise ValueError("Expected iaiops.drift-dataset/v1")
    policy = data.get("policy", {})
    if not isinstance(policy, dict) or not all(
        text(policy.get(k)) for k in ("revision", "unit", "condition")
    ):
        raise ValueError("Declare a frozen revision, unit and operating condition")
    allowed = ENGINE_FIELDS | {"revision", "unit", "condition", "stride_samples"}
    if set(policy) - allowed:
        raise ValueError("Unknown frozen-policy fields")
    stride = policy.get("stride_samples")
    if type(stride) is not int or not 1 <= stride <= 1000:
        raise ValueError("stride_samples must be an integer in 1..1000")
    reference = data.get("reference", {})
    if not isinstance(reference, dict) or not text(reference.get("source_group")):
        raise ValueError("Reference needs a source group")
    cases = data.get("cases")
    if not isinstance(cases, list) or not 1 <= len(cases) <= 8:
        raise ValueError("Supply 1..8 cases per bounded evaluation batch")
    engine = {k: v for k, v in policy.items() if k in ENGINE_FIELDS}
    if (
        not text(engine.get("tag"))
        or not number(engine.get("max_gap_s"))
        or engine["max_gap_s"] <= 0
    ):
        raise ValueError("Declare tag and positive max_gap_s")
    if not isinstance(reference.get("samples"), list):
        raise ValueError("Reference needs samples")
    ids = set()
    groups, work = {reference["source_group"]}, 0
    prepared = []
    for case in cases:
        if not isinstance(case, dict) or not all(
            text(case.get(k)) for k in ("id", "source_group", "unit", "condition")
        ):
            raise ValueError("Cases need explicit identity, source group, unit and condition")
        if case["id"] in ids:
            raise ValueError("Duplicate case id")
        ids.add(case["id"])
        if case["source_group"] in groups:
            raise ValueError("Reference/evaluation source leakage or duplicate case group")
        groups.add(case["source_group"])
        if any(case[k] != policy[k] for k in ("unit", "condition")):
            raise ValueError("Case outside declared unit/condition applicability")
        rows = case.get("samples")
        if not isinstance(rows, list) or not 1 <= len(rows) <= 1000:
            raise ValueError("Each case needs 1..1000 samples")
        label = case.get("label")
        if (
            not isinstance(label, dict)
            or type(label.get("event")) is not bool
            or not text(label.get("by"))
        ):
            raise ValueError("Cases need an independently declared event label and author")
        onset = label.get("onset_elapsed_s")
        if label["event"] and (not number(onset) or onset <= 0):
            raise ValueError("Simulated events need an explicit positive onset time")
        if not label["event"] and onset is not None:
            raise ValueError("Negative cases cannot carry an onset")
        previous = None
        for row in rows:
            if (
                not isinstance(row, dict)
                or not number(row.get("elapsed_s"))
                or row["elapsed_s"] < 0
            ):
                raise ValueError("Every sample needs declared nonnegative elapsed_s")
            dt = timestamp(row.get("ts"))
            if previous:
                elapsed = row["elapsed_s"] - previous[0]
                if elapsed <= 0 or abs((dt - previous[1]).total_seconds() - elapsed) > 1e-6:
                    raise ValueError("Elapsed and source clocks must be consistent and increasing")
            previous = row["elapsed_s"], dt
        if label["event"] and not rows[0]["elapsed_s"] <= onset <= rows[-1]["elapsed_s"]:
            raise ValueError("Observation does not cover the declared event onset")
        ends = sorted(set([*range(stride, len(rows) + 1, stride), len(rows)]))
        work += sum(ends)
        prepared.append((case, rows, ends))
    if work > MAX_WORK:
        raise ValueError("Assessment work exceeds batch budget; increase stride or split runs")
    points = scored = false_alerts = faults = detected = 0
    normal_seconds = 0.0
    delays, output = [], []
    for case, rows, ends in prepared:
        event = case["label"]["event"]
        onset = case["label"].get("onset_elapsed_s")
        faults += int(event)
        prior_alert = False
        prior_end = 0
        first_detection = None
        checks = []
        for end in ends:
            # Labels are deliberately excluded from the pure detector invocation.
            result = slow_drift(reference["samples"], rows[:end], **engine)
            points += 1
            available = result["status"] != "insufficient_data"
            scored += int(available)
            now = rows[end - 1]["elapsed_s"]
            alert = available and result["status"] == "drift"
            if alert and not prior_alert:
                if not event or now < onset:
                    false_alerts += 1
                elif first_detection is None:
                    first_detection = now
            interval = rows[max(0, prior_end - 1) : end]
            covered = (
                available
                and all(
                    r.get("quality") == "good"
                    and not r.get("blind", False)
                    and number(r.get("value"))
                    for r in interval
                )
                and all(
                    b["elapsed_s"] - a["elapsed_s"] <= engine["max_gap_s"]
                    for a, b in zip(interval, interval[1:])
                )
            )
            if covered:
                start = interval[0]["elapsed_s"]
                stop = min(now, onset) if event else now
                normal_seconds += max(0.0, stop - start)
            checks.append(
                {
                    "elapsed_s": now,
                    "status": result["status"],
                    "signal": result["signal"],
                    "missing": result.get("missing", []),
                }
            )
            # Abstention does not prove an active signal cleared.
            if available:
                prior_alert = bool(alert)
            prior_end = end
        delay = None if first_detection is None else first_detection - onset
        if delay is not None:
            detected += 1
            delays.append(delay)
        output.append(
            {
                "id": case["id"],
                "source_group": case["source_group"],
                "case_sha256": digest(case),
                "label": case["label"],
                "detection_delay_s": delay,
                "assessments": checks,
            }
        )
    hours = normal_seconds / 3600
    return {
        "schema": "iaiops.drift-evaluation/v1",
        "input_sha256": digest(data),
        "policy": policy,
        "reference_sha256": digest(reference),
        "cases": output,
        "metrics": {
            "assessments": points,
            "abstained": points - scored,
            "assessment_coverage": scored / points,
            "simulated_events": faults,
            "detected_events": detected,
            "event_recall": detected / faults if faults else None,
            "false_alert_episodes": false_alerts,
            "scored_normal_hours": hours,
            "false_alerts_per_scored_normal_hour": false_alerts / hours if hours else None,
            "detection_delays_s": delays,
            "physical_predictive_lead_s": None,
        },
        "scope": (
            "Declared simulation labels and assessment grid; not field accuracy, diagnosis or RUL"
        ),
    }


def engine_hashes() -> dict:
    """Source fingerprints, not a signature or a release attestation."""
    import hashlib
    from pathlib import Path

    from iaiops.core.brain import baseline, diagnostics, drift, pdm_math
    from iaiops.core.evaluation import bundle
    from iaiops.core.evaluation import drift as evaluation

    return {
        m.__name__: hashlib.sha256(Path(m.__file__).read_bytes()).hexdigest()
        for m in (drift, baseline, diagnostics, pdm_math, evaluation, bundle)
    }


def read_bundle(path) -> dict:
    from iaiops.core.evaluation.bundle import read_evaluation

    report, _, _, _ = read_evaluation(
        path,
        schema="iaiops.drift-evaluation-bundle/v1",
        evaluator=evaluate,
        additional_engine_hashes=engine_hashes(),
    )
    return report
