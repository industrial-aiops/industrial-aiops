"""Compare declared maintenance windows using local, row-addressable evidence."""

import argparse
import csv
import json
from collections import Counter
from dataclasses import dataclass
from datetime import UTC, datetime
from decimal import Decimal, InvalidOperation
from fractions import Fraction
from pathlib import Path
from zipfile import BadZipFile

from iaiops.core.governance.input_paths import agent_readable_path

FIELDS = ("pressure_bar", "flow_m3_min")
IDENTITY = ("station", "meter_boundary", "operating_state")
DECISION_FIELDS = {*IDENTITY, *FIELDS, "start", "end", "value", "unit_state"}
MODES = {
    "interval_kwh": "value kWh / duration h",
    "interval_average_kw": "value kW",
    "cumulative_kwh": "(closing kWh - opening kWh) / duration h",
    "instantaneous_kw": None,
}
ZERO = Fraction(0)


def timestamp(value):
    if not isinstance(value, str):
        raise ValueError("Timestamp must be ISO 8601 text with a UTC offset")
    parsed = datetime.fromisoformat(value.strip())
    if parsed.utcoffset() is None:
        raise ValueError("Timestamp is missing its UTC offset")
    return parsed.astimezone(UTC)


def number(value):
    try:
        result = Decimal(str(value).strip())
    except InvalidOperation:
        raise ValueError("Expected a finite nonnegative number") from None
    if not result.is_finite() or result < 0:
        raise ValueError("Expected a finite nonnegative number")
    return result


def hours(duration):
    seconds = duration.days * 86400 + duration.seconds
    return Fraction(seconds * 1_000_000 + duration.microseconds, 3_600_000_000)


def has_meter_value(row):
    try:
        number(row.values.get("value"))
    except ValueError:
        return False
    return True


def label(value):
    return value.strip() if isinstance(value, str) else ""


@dataclass
class Policy:
    mode: str
    identity: dict
    windows: dict
    tolerances: dict
    units_required: bool
    max_gap_hours: Fraction | None

    @classmethod
    def read(cls, config):
        mode = config["mode"]
        if mode not in MODES:
            raise ValueError(f"Unknown mode: {mode}")
        identity = {name: label(config[name]) for name in IDENTITY}
        if not all(identity.values()):
            raise ValueError("Station, meter boundary and operating state must be declared")
        pre, repair_start, repair_end, retest, post = (
            timestamp(config[key])
            for key in ("pre_start", "repair_start", "repair_end", "retest_start", "post_end")
        )
        if not pre < repair_start < repair_end <= retest < post:
            raise ValueError(
                "Require pre_start < repair_start < repair_end <= retest_start < post_end"
            )
        tolerances = config.get("tolerances", {})
        if not isinstance(tolerances, dict) or tolerances.keys() - set(FIELDS):
            raise ValueError("Tolerance keys must be pressure_bar or flow_m3_min")
        tolerances = {key: number(value) for key, value in tolerances.items()}
        units_required = config.get("match_unit_state", False)
        if not isinstance(units_required, bool):
            raise ValueError("match_unit_state must be a boolean")
        gap = None
        if mode == "cumulative_kwh":
            gap = Fraction(number(config["max_gap_minutes"])) / 60
            if gap == 0:
                raise ValueError("max_gap_minutes must be positive")
        return cls(
            mode,
            identity,
            {"pre": (pre, repair_start), "post": (retest, post)},
            tolerances,
            units_required,
            gap,
        )


def records(path, sheet):
    if path.suffix.lower() == ".csv":
        if sheet is not None:
            raise ValueError("--sheet only applies to XLSX")
        with path.open(encoding="utf-8-sig", newline="") as source:
            reader = csv.reader(source, strict=True)
            header = next(reader, None)
            # csv.reader.line_num also counts embedded newlines in quoted cells.
            end_line = reader.line_num
            entries = []
            for values in reader:
                entries.append((end_line + 1, values))
                end_line = reader.line_num
            return header, entries
    if path.suffix.lower() == ".xlsx":
        if not sheet:
            raise ValueError("Declare --sheet for XLSX")
        try:
            from openpyxl import load_workbook
        except ImportError:
            raise ValueError("XLSX input requires openpyxl 3.1") from None
        workbook = load_workbook(path, read_only=True, data_only=False, keep_links=False)
        try:
            if sheet not in workbook.sheetnames:
                raise ValueError(f"Worksheet not found: {sheet}")
            rows = enumerate(workbook[sheet].iter_rows(), start=1)
            _, header_cells = next(rows, (1, ()))
            if any(cell.data_type == "f" for cell in header_cells):
                raise ValueError(f"{path} / {sheet} / row 1: formula in the header")
            header = [cell.value for cell in header_cells]
            entries = []
            for row_number, cells in rows:
                for key, cell in zip(header, cells, strict=False):
                    if label(key) in DECISION_FIELDS and cell.data_type == "f":
                        raise ValueError(
                            f"{path} / {sheet} / row {row_number}: formula in {label(key)}"
                        )
                entries.append((row_number, [cell.value for cell in cells]))
            return header, entries
        finally:
            workbook.close()
    raise ValueError("Input must be a CSV or XLSX file")


@dataclass
class Reading:
    source: dict
    values: dict
    start: datetime | None
    end: datetime | None
    reason: str | None = None


@dataclass
class Candidate:
    sources: list
    start: datetime
    end: datetime
    side: str | None
    duration: Fraction
    mean_kw: Fraction | None
    conditions: dict
    reason: str | None
    matched_with: str | None = None
    values: tuple = ()
    formula: str | None = None

    @property
    def id(self):
        return "+".join(source["id"] for source in self.sources)


def parse_readings(path, sheet, policy):
    header, rows = records(path, sheet)
    if not header:
        raise ValueError("Missing header")
    columns = [label(value) for value in header]
    named = [name for name in columns if name]
    required = {*IDENTITY, "start", "value"}
    if policy.mode.startswith("interval_"):
        required.add("end")
    if len(set(named)) != len(named) or required.difference(named):
        raise ValueError(f"Duplicate or missing columns; missing: {sorted(required - set(named))}")
    readings = []
    for line, row in rows:
        if all(value is None or value == "" for value in row):
            continue
        values = {key: value for key, value in zip(columns, row, strict=False) if key}
        source = {"id": f"row-{line}", "file": str(path), "sheet": sheet, "row": line}
        expected_meter = all(label(values.get(key)) == policy.identity[key] for key in IDENTITY[:2])
        reason = None if expected_meter else "different_station_or_meter_boundary"
        start = end = None
        try:
            start = timestamp(values.get("start"))
            end = timestamp(values.get("end")) if policy.mode.startswith("interval_") else start
            if policy.mode.startswith("interval_") and end <= start:
                raise ValueError("nonpositive duration")
        except ValueError:
            reason = reason or "invalid_or_missing_timestamp"
        readings.append(Reading(source, values, start, end, reason))
    return readings


def make_candidate(rows, policy, structural_reason=None):
    start, end = rows[0].start, rows[-1].end
    duration = hours(end - start)
    side = next((key for key, (lo, hi) in policy.windows.items() if lo <= start < end <= hi), None)
    reason = structural_reason
    if not side:
        reason = reason or "outside_candidate_windows_or_crosses_boundary"
    if policy.max_gap_hours is not None and duration > policy.max_gap_hours:
        reason = reason or "gap_exceeds_declared_maximum"
    if any(
        label(row.values.get("operating_state")) != policy.identity["operating_state"]
        for row in rows
    ):
        reason = reason or "different_or_missing_operating_state"

    conditions, readings, mean = {}, (), None
    if not reason:
        try:
            readings = tuple(number(row.values.get("value")) for row in rows)
        except ValueError:
            reason = "invalid_or_missing_meter_value"
    if not reason and len(readings) == 2 and readings[1] < readings[0]:
        reason = "cumulative_meter_decreased_or_reset"

    if not reason:
        for field in policy.tolerances:
            try:
                conditions[field] = tuple(number(row.values.get(field)) for row in rows)
            except ValueError:
                reason = f"invalid_or_missing_{field}"
                break
        if policy.units_required:
            states = tuple(label(row.values.get("unit_state")) for row in rows)
            if all(states):
                conditions["unit_state"] = states
            else:
                reason = reason or "missing_unit_state"
    if not reason:
        match policy.mode:
            case "cumulative_kwh":
                mean = (Fraction(readings[1]) - Fraction(readings[0])) / duration
            case "interval_kwh":
                mean = Fraction(readings[0]) / duration
            case "interval_average_kw":
                mean = Fraction(readings[0])
    return Candidate(
        [row.source for row in rows],
        start,
        end,
        side,
        duration,
        mean,
        conditions,
        reason,
        values=readings,
        formula=MODES[policy.mode],
    )


def candidates_for(readings, policy):
    ordered = sorted(
        (row for row in readings if row.reason is None),
        key=lambda row: (row.start, row.source["row"]),
    )
    if policy.mode == "instantaneous_kw":
        for row in ordered:
            row.reason = "instantaneous_kw_without_integration"
        return []
    if policy.mode == "cumulative_kwh":
        # An unlocatable sample in this meter stream can hide a gap or reset.
        uncertain = any(row.reason == "invalid_or_missing_timestamp" for row in readings)
        counts = Counter(row.start for row in ordered)
        result = []
        for left, right in zip(ordered, ordered[1:], strict=False):
            reason = None
            if counts[left.start] > 1 or counts[right.start] > 1:
                reason = "duplicate_cumulative_timestamp"
            elif uncertain:
                reason = "meter_stream_contains_unlocatable_sample"
            result.append(make_candidate([left, right], policy, reason))
        if len(ordered) == 1:
            ordered[0].reason = "cumulative_reading_has_no_neighbor"
        return result

    overlaps = set()
    latest = None
    for row in ordered:
        if latest is not None and row.start < latest.end:
            overlaps.update((latest.source["id"], row.source["id"]))
        if latest is None or row.end > latest.end:
            latest = row
    return [
        make_candidate(
            [row], policy, "overlapping_intervals" if row.source["id"] in overlaps else None
        )
        for row in ordered
    ]


def match_reasons(left, right, policy):
    reasons = []
    for field, tolerance in policy.tolerances.items():
        if any(
            abs(a - b) > tolerance
            for a, b in zip(left.conditions[field], right.conditions[field], strict=True)
        ):
            reasons.append(f"outside_{field}_tolerance")
    if policy.units_required and left.conditions["unit_state"] != right.conditions["unit_state"]:
        reasons.append("different_unit_state")
    return reasons


def match_candidates(candidates, policy):
    eligible = {
        side: [item for item in candidates if item.side == side and item.reason is None]
        for side in policy.windows
    }
    pairs, rejected = [], []
    for left in eligible["pre"]:
        for right in eligible["post"]:
            if right.matched_with:
                continue
            reasons = match_reasons(left, right, policy)
            if reasons:
                rejected.append({"pre": left.id, "post": right.id, "reasons": reasons})
                continue
            left.matched_with, right.matched_with = right.id, left.id
            pairs.append((left, right, min(left.duration, right.duration)))
            break
    for items in eligible.values():
        for item in items:
            if not item.matched_with:
                item.reason = "no_compatible_unused_counterpart"
    return pairs, eligible, rejected


def compare(path, sheet, config):
    policy = Policy.read(config)
    readings = parse_readings(path, sheet, policy)
    # Include unusable metering rows when checking whether a retest export exists.
    lo, hi = policy.windows["post"]
    has_post = any(
        row.start is not None
        and row.end is not None
        and row.reason is None
        and has_meter_value(row)
        and (
            lo <= row.start < hi
            or (row.end > row.start and row.start < hi and row.end > lo)
            or (policy.mode == "cumulative_kwh" and row.start == hi)
        )
        for row in readings
    )
    available = {
        field
        for row in readings
        if row.reason != "different_station_or_meter_boundary"
        and label(row.values.get("operating_state")) == policy.identity["operating_state"]
        for field in (*FIELDS, "unit_state")
        if row.values.get(field) not in (None, "")
    }
    undeclared = available.difference(policy.tolerances)
    if policy.units_required:
        undeclared.discard("unit_state")
    if undeclared:
        raise ValueError(f"Declare matching rules for available fields: {sorted(undeclared)}")
    candidates = candidates_for(readings, policy)
    pairs, eligible, rejected = match_candidates(candidates, policy)
    shared_hours = sum((weight for _, _, weight in pairs), ZERO)
    metric = None
    status = "unable_to_compare"
    if shared_hours:
        before = sum((left.mean_kw * weight for left, _, weight in pairs), ZERO) / shared_hours
        after = sum((right.mean_kw * weight for _, right, weight in pairs), ZERO) / shared_hours
        change = after - before
        metric = {
            "name": "matched_average_power_kw",
            "pre_kw": before,
            "post_kw": after,
            "change_kw": change,
            "change_percent": change * 100 / before if before else None,
            "formula": "sum(candidate mean kW * min(pair durations h)) / sum(shared pair h)",
            "zero_baseline": before == 0,
        }
        status = "decrease_observed" if change < 0 else "no_decrease_observed"

    return {
        "status": status,
        "retest_pending": not has_post,
        "metric": metric,
        "input_policy": config,
        "limitations": [
            *(f"{field} was not constrained" for field in FIELDS if field not in policy.tolerances),
            *([] if policy.units_required else ["unit_state was not constrained"]),
            "Only the matched windows are represented; site energy savings are unverified.",
        ],
        "coverage": {
            side: {
                "requested_window_hours": hours(end - start),
                "eligible_candidates": len(eligible[side]),
                "eligible_hours": sum((item.duration for item in eligible[side]), ZERO),
                "matched_candidates": len(pairs),
                "shared_comparison_hours": shared_hours,
            }
            for side, (start, end) in policy.windows.items()
        },
        "pairs": [
            {"pre": left.id, "post": right.id, "shared_hours": weight}
            for left, right, weight in pairs
        ],
        "rejected_pairs": rejected,
        "candidates": [{"id": item.id, **vars(item)} for item in candidates],
        "excluded_rows": [
            {"source": row.source, "reason": row.reason} for row in readings if row.reason
        ],
    }


def encode(value):
    if isinstance(value, Fraction):
        return str(Decimal(value.numerator) / Decimal(value.denominator))
    if isinstance(value, Decimal):
        return str(value)
    if isinstance(value, datetime):
        return value.isoformat()
    raise TypeError(f"Cannot encode {type(value).__name__}")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--data", required=True, type=Path)
    parser.add_argument("--sheet")
    parser.add_argument("--maintenance", required=True, type=Path)
    args = parser.parse_args()
    try:
        data_path = agent_readable_path(str(args.data), suffixes=(".csv", ".xlsx"))
        policy_path = agent_readable_path(str(args.maintenance), suffixes=(".json",))
        with policy_path.open(encoding="utf-8") as source:
            config = json.load(source)
        report = compare(data_path, args.sheet, config)
    except (OSError, ValueError, KeyError, TypeError, csv.Error, BadZipFile) as error:
        parser.error(str(error))
    report["policy_file"] = str(policy_path)
    print(json.dumps(report, ensure_ascii=False, indent=2, default=encode))


if __name__ == "__main__":
    main()
