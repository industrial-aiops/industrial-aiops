"""Frozen-reference statistical drift, pure stdlib; never a physical diagnosis."""

from __future__ import annotations

import math
from datetime import datetime

from iaiops.core.brain._shared import num
from iaiops.core.brain.baseline import learn_baseline
from iaiops.core.brain.pdm_math import theil_sen

MAX_ROWS = 5000


def _number(value):
    try:
        return num(value)
    except OverflowError:
        return None


def _rows(raw: list[dict], tag: str) -> list[dict | None]:
    if not isinstance(raw, list) or len(raw) > MAX_ROWS:
        raise ValueError(f"Supply a list with at most {MAX_ROWS} samples")
    result = []
    previous = None
    for row in raw:
        if not isinstance(row, dict):
            result.append(None)
            continue
        try:
            dt = datetime.fromisoformat(str(row.get("ts", "")).replace("Z", "+00:00"))
        except ValueError:
            result.append(None)
            continue
        if dt.tzinfo is None:
            result.append(None)
            continue
        if previous is not None and dt <= previous:
            raise ValueError("Samples must have strictly increasing source timestamps")
        previous = dt
        value = _number(row.get("value"))
        quality = row.get("quality")
        good = quality in ("good", "ok") or (type(quality) is int and quality == 0)
        if (
            not good
            or row.get("blind", False)
            or value is None
            or abs(value) > 1e100
            or isinstance(row.get("value"), bool)
            or row.get("tag", tag) != tag
        ):
            result.append(None)
        else:
            result.append({"ts": dt.isoformat(), "value": value, "quality": "good", "dt": dt})
    return result


def _positive(value: float, name: str) -> float:
    if isinstance(value, bool) or _number(value) is None or float(value) <= 0:
        raise ValueError(f"{name} must be positive and finite")
    return float(value)


def slow_drift(
    reference: list[dict],
    samples: list[dict],
    tag: str,
    max_gap_s: float,
    lower: float | None = None,
    upper: float | None = None,
    min_reference_samples: int = 100,
    min_reference_span_s: float = 86400,
    min_monitor_samples: int = 30,
    alpha: float = 0.2,
    cusum_k: float = 0.5,
    cusum_h: float = 5.0,
    ewma_limit: float = 3.0,
    changes: list[dict] | None = None,
) -> dict:
    """Assess the latest contiguous segment against an earlier frozen normal band.

    Explicit good quality and timezone-aware source clocks are required. Unknown,
    bad, blind or invalid samples break continuity. No interpolation or training.
    CUSUM/EWMA plus agreeing robust slope must persist for three samples. Limits and
    thresholds are caller policy, not calibrated fault probabilities. ETA assumes
    the latest slope continues; null means unavailable, not unlimited life.
    """
    if not isinstance(tag, str) or not tag.strip() or len(tag) > 128:
        raise ValueError("An explicit tag of at most 128 characters is required")
    max_gap_s = _positive(max_gap_s, "max_gap_s")
    min_reference_span_s = _positive(min_reference_span_s, "min_reference_span_s")
    for n in (min_reference_samples, min_monitor_samples):
        if type(n) is not int or not 3 <= n <= MAX_ROWS:
            raise ValueError("Sample minima must be integers in 3..5000")
    alpha = _positive(alpha, "alpha")
    if alpha > 1:
        raise ValueError("alpha must be <= 1")
    cusum_k = _positive(cusum_k, "cusum_k")
    cusum_h = _positive(cusum_h, "cusum_h")
    ewma_limit = _positive(ewma_limit, "ewma_limit")
    for limit in (lower, upper):
        if limit is not None and (isinstance(limit, bool) or _number(limit) is None):
            raise ValueError("Limits must be finite numbers")
    lower = float(lower) if lower is not None else None
    upper = float(upper) if upper is not None else None
    if lower is not None and upper is not None and lower >= upper:
        raise ValueError("lower must be below upper")
    ref = [r for r in _rows(reference, tag) if r is not None]
    monitor = _rows(samples, tag)
    base = learn_baseline(ref, tag, min_reference_samples, min_reference_span_s, changes)
    report = {
        "schema": "iaiops.slow-drift/v1",
        "tag": tag,
        "status": "insufficient_data",
        "baseline": base,
        "signal": None,
        "policy": {
            "max_gap_s": max_gap_s,
            "alpha": alpha,
            "cusum_k": cusum_k,
            "cusum_h": cusum_h,
            "ewma_limit": ewma_limit,
            "min_reference_samples": min_reference_samples,
            "min_reference_span_s": min_reference_span_s,
            "lower": lower,
            "upper": upper,
            "slope_method": "Theil-Sen",
            "slope_window_samples": 30,
            "min_monitor_samples": min_monitor_samples,
            "sustain_samples": 3,
        },
        "note": "Statistical signal only; no physical cause, health guarantee or calibrated risk.",
    }
    if base["status"] != "ok":
        report["missing"] = base["missing"]
        return report
    end = ref[-1]["dt"]
    if any(r is not None and r["dt"] <= end for r in monitor):
        raise ValueError("Monitoring must be strictly after the frozen reference")
    for change in changes or []:
        if not isinstance(change, dict):
            raise ValueError("Changes must be timestamped objects")
        try:
            dt = datetime.fromisoformat(str(change["ts"]).replace("Z", "+00:00"))
        except (ValueError, KeyError) as exc:
            raise ValueError("Changes require valid source timestamps") from exc
        if dt.tzinfo is None:
            raise ValueError("Changes require timezone-aware timestamps")
        if dt > end:
            report["missing"] = ["Process changed after reference; learn a new reference"]
            return report
    center = base["band"]["median"]
    sigma = 1.4826 * base["band"]["mad"]
    if not math.isfinite(sigma) or sigma <= 0:
        report["missing"] = ["Reference has zero MAD; noise scale cannot be inferred"]
        return report
    segment = []
    resets = skipped = 0
    for row in monitor:
        if row is None:
            segment = []
            resets += 1
            skipped += 1
        else:
            if segment and (row["dt"] - segment[-1]["dt"]).total_seconds() > max_gap_s:
                segment = []
                resets += 1
            segment.append(row)
    report.update(
        {
            "continuity_resets": resets,
            "excluded_samples": skipped,
            "contiguous_samples": len(segment),
        }
    )
    if len(segment) < min_monitor_samples:
        report["missing"] = [f"Need {min_monitor_samples} contiguous good samples"]
        return report
    hi = lo = ewma = 0.0
    run = 0
    detected = onset = None
    direction = 0
    slope = 0.0
    for i, row in enumerate(segment):
        z = (row["value"] - center) / sigma
        hi = max(0.0, hi + z - cusum_k)
        lo = max(0.0, lo - z - cusum_k)
        ewma = alpha * z + (1 - alpha) * ewma
        bound = ewma_limit * math.sqrt(alpha / (2 - alpha) * (1 - (1 - alpha) ** (2 * (i + 1))))
        tail = segment[max(0, i - 30 + 1) : i + 1]
        times = [(r["dt"] - tail[0]["dt"]).total_seconds() for r in tail]
        slope = theil_sen(times, [r["value"] for r in tail])
        if not all(math.isfinite(v) for v in (hi, lo, ewma, slope)):
            report["missing"] = ["Numeric range exceeds reliable statistics"]
            return report
        current = (
            1
            if hi > cusum_h and ewma > bound and slope > 0
            else (-1 if lo > cusum_h and ewma < -bound and slope < 0 else 0)
        )
        if current and i + 1 >= min_monitor_samples:
            if run == 0 or current != direction:
                run = 0
                onset = row["ts"]
                detected = None
            run += 1
            if run == 3:
                detected = row["ts"]
        else:
            run = 0
            onset = detected = None
        direction = current
    report.update(
        {
            "status": "drift" if detected else "no_signal",
            "statistics": {
                "cusum_high": hi,
                "cusum_low": lo,
                "ewma_z": ewma,
                "slope_per_second": slope,
                "scale_mad": sigma,
            },
            "window": {"from_ts": segment[0]["ts"], "to_ts": segment[-1]["ts"]},
            "samples": [{"ts": r["ts"], "value": r["value"]} for r in segment[-20:]],
        }
    )
    if detected:
        value = segment[-1]["value"]
        limit = upper if direction > 0 else lower
        eta = None if limit is None else max(0.0, (limit - value) / slope)
        report["signal"] = {
            "direction": "up" if direction > 0 else "down",
            "candidate_start_ts": onset,
            "detected_at": detected,
            "slope_per_second": slope,
            "limit": limit,
            "eta_to_limit_s": eta,
            "eta_scope": "Linear continuation of latest sample-window slope",
        }
    return report
