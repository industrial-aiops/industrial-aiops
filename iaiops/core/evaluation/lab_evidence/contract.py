"""Bounded synthetic fixture contract; no instrument I/O or scientific inference."""

from __future__ import annotations

import csv
import io
import json
import math
import re
from datetime import datetime

SCHEMA = "iaiops.lab-fixture/v1"
LIMIT = 8_000_000
MAX_ATTACHMENT_BYTES = 262_144
MAX_CONTENT_BYTES = 4_000_000
MAX_TRACE_ROWS = 10_000
MAX_JSON_DEPTH = 16
KINDS = frozenset({"raw_curve", "result_export", "method_record", "qc_record"})
OUTCOMES = frozenset({"positive", "negative", "inconclusive", "not_measured"})
TOP_FIELDS = frozenset(
    {"schema", "synthetic", "declared_by", "qc_policy_revision", "max_snapshot_age_s", "runs"}
)
RUN_FIELDS = frozenset(
    {
        "run_id",
        "sample_id",
        "method_revision",
        "instrument_id",
        "start",
        "end",
        "snapshot_at",
        "clock_verified",
        "scientific_outcome",
        "method_qc",
        "attachments",
        "context_events",
    }
)
ATTACHMENT_FIELDS = frozenset(
    {"kind", "run_id", "sample_id", "method_revision", "content", "sha256"}
)
EVENT_FIELDS = frozenset({"id", "observation", "start", "end"})


class ContractError(ValueError):
    """Stable first-error code and JSON-style path, without echoing payload values."""

    def __init__(self, code: str, path: str):
        self.code, self.path = code, path
        super().__init__(f"{code} at {path}")

    def as_dict(self) -> dict:
        return {"schema": "iaiops.lab-contract-error/v1", "code": self.code, "path": self.path}


def clock(value: object, path: str = "$") -> datetime:
    if not isinstance(value, str) or not re.fullmatch(
        r"\d{4}-\d{2}-\d{2}T\d{2}:\d{2}:\d{2}(?:\.\d{1,6})?(?:Z|[+-](?:[01]\d|2[0-3]):[0-5]\d)",
        value,
    ):
        raise ContractError("invalid_timestamp", path)
    if value.endswith("-00:00"):
        raise ContractError("invalid_timestamp", path)
    try:
        result = datetime.fromisoformat(value)
    except ValueError:
        raise ContractError("invalid_timestamp", path) from None
    if result.tzinfo is None or result.utcoffset() is None:
        raise ContractError("invalid_timestamp", path)
    return result


def _text(value: object, path: str) -> str:
    if not isinstance(value, str) or not value.strip() or len(value) > 512:
        raise ContractError("invalid_text", path)
    try:
        value.encode("utf-8")
    except UnicodeEncodeError:
        raise ContractError("invalid_utf8", path) from None
    return value


def _object(value: object, fields: frozenset, path: str, optional: frozenset = frozenset()):
    if type(value) is not dict:
        raise ContractError("expected_object", path)
    for field in sorted(fields):
        if field not in value:
            raise ContractError("required_field", f"{path}.{field}")
    if set(value) - fields - optional:
        # Unknown keys are intentionally not reflected (they may contain sensitive text).
        raise ContractError("unsupported_field", path)


def _list(value: object, minimum: int, maximum: int, path: str):
    if type(value) is not list:
        raise ContractError("expected_list", path)
    if not minimum <= len(value) <= maximum:
        raise ContractError("list_limit", path)


def _enum(value: object, allowed, path: str):
    if not isinstance(value, str) or value not in allowed:
        raise ContractError("unsupported_value", path)


def loads(raw: bytes | str, path: str = "$") -> object:
    """Strict, bounded JSON decoding, including duplicate keys and nesting."""
    if not isinstance(raw, (bytes, str)):
        raise ContractError("invalid_json", path)
    if len(raw) > LIMIT:
        raise ContractError("input_too_large", path)
    try:
        if isinstance(raw, bytes):
            raw = raw.decode("utf-8")
        elif len(raw.encode("utf-8")) > LIMIT:
            raise ContractError("input_too_large", path)
    except UnicodeError:
        raise ContractError("invalid_utf8", path) from None
    depth, quoted, escaped = 0, False, False
    for char in raw:
        if quoted:
            if escaped:
                escaped = False
            elif char == "\\":
                escaped = True
            elif char == '"':
                quoted = False
        elif char == '"':
            quoted = True
        elif char in "[{":
            depth += 1
            if depth > MAX_JSON_DEPTH:
                raise ContractError("json_depth_limit", path)
        elif char in "]}":
            depth -= 1

    def pairs(items):
        result = {}
        for key, value in items:
            if key in result:
                raise ContractError("duplicate_json_key", path)
            result[key] = value
        return result

    def constant(_):
        raise ContractError("nonfinite_json_number", path)

    def number(value):
        result = float(value)
        if not math.isfinite(result):
            raise ContractError("nonfinite_json_number", path)
        return result

    try:
        return json.loads(raw, object_pairs_hook=pairs, parse_constant=constant, parse_float=number)
    except ContractError:
        raise
    except (ValueError, RecursionError):
        raise ContractError("invalid_json", path) from None


def validate_fixture(data: object) -> None:
    """Validate declarations and resource limits before any assessment or audit."""
    _object(data, TOP_FIELDS, "$")
    if data["schema"] != SCHEMA:
        raise ContractError("unsupported_schema", "$.schema")
    if data["synthetic"] is not True:
        raise ContractError("synthetic_only", "$.synthetic")
    for key in ("declared_by", "qc_policy_revision"):
        _text(data[key], f"$.{key}")
    age = data["max_snapshot_age_s"]
    if type(age) is not int or not 1 <= age <= 86_400:
        raise ContractError("invalid_snapshot_policy", "$.max_snapshot_age_s")
    _list(data["runs"], 1, 100, "$.runs")
    seen, total = {}, 0
    for index, run in enumerate(data["runs"]):
        path = f"$.runs[{index}]"
        _object(run, RUN_FIELDS, path, frozenset({"retest_of"}))
        for key in ("run_id", "sample_id", "instrument_id", "method_revision"):
            _text(run[key], f"{path}.{key}")
        if run["run_id"] in seen:
            raise ContractError("duplicate_run", f"{path}.run_id")
        _enum(run["scientific_outcome"], OUTCOMES, f"{path}.scientific_outcome")
        _enum(run["method_qc"], {"accepted", "rejected", "not_provided"}, f"{path}.method_qc")
        if type(run["clock_verified"]) is not bool:
            raise ContractError("expected_boolean", f"{path}.clock_verified")
        start, end = (clock(run[key], f"{path}.{key}") for key in ("start", "end"))
        clock(run["snapshot_at"], f"{path}.snapshot_at")
        if start >= end:
            raise ContractError("invalid_window", path)
        previous = run.get("retest_of")
        if previous is not None:
            _text(previous, f"{path}.retest_of")
            if previous not in seen or seen[previous]["sample_id"] != run["sample_id"]:
                raise ContractError("invalid_retry_predecessor", f"{path}.retest_of")
            if clock(seen[previous]["end"]) > start:
                raise ContractError("retry_time_order", f"{path}.retest_of")
        _list(run["attachments"], 0, len(KINDS), f"{path}.attachments")
        found = set()
        for number, entry in enumerate(run["attachments"]):
            item = f"{path}.attachments[{number}]"
            _object(entry, ATTACHMENT_FIELDS, item)
            _enum(entry["kind"], KINDS, f"{item}.kind")
            if entry["kind"] in found:
                raise ContractError("duplicate_attachment_kind", f"{item}.kind")
            found.add(entry["kind"])
            for key in ("run_id", "sample_id", "method_revision"):
                _text(entry[key], f"{item}.{key}")
            if not isinstance(entry["sha256"], str) or not re.fullmatch(
                r"[0-9a-f]{64}", entry["sha256"]
            ):
                raise ContractError("invalid_sha256", f"{item}.sha256")
            content = entry["content"]
            if not isinstance(content, str):
                raise ContractError("expected_text", f"{item}.content")
            if len(content) > MAX_ATTACHMENT_BYTES:
                raise ContractError("attachment_bytes_limit", f"{item}.content")
            try:
                size = len(content.encode("utf-8"))
            except UnicodeEncodeError:
                raise ContractError("invalid_utf8", f"{item}.content") from None
            if size > MAX_ATTACHMENT_BYTES:
                raise ContractError("attachment_bytes_limit", f"{item}.content")
            total += size
            if total > MAX_CONTENT_BYTES:
                raise ContractError("total_content_limit", "$.runs")
            if entry["kind"] == "raw_curve":
                try:
                    for row, _ in enumerate(csv.reader(io.StringIO(content), strict=True)):
                        if row > MAX_TRACE_ROWS:
                            raise ContractError("trace_rows_limit", f"{item}.content")
                except csv.Error:
                    # Malformed evidence becomes a gap in assessment, not a valid trace.
                    pass
        _list(run["context_events"], 0, 20, f"{path}.context_events")
        event_ids = set()
        for number, event in enumerate(run["context_events"]):
            item = f"{path}.context_events[{number}]"
            _object(event, EVENT_FIELDS, item)
            for key in ("id", "observation"):
                _text(event[key], f"{item}.{key}")
            if event["id"] in event_ids:
                raise ContractError("duplicate_event", f"{item}.id")
            event_ids.add(event["id"])
            if clock(event["start"], f"{item}.start") >= clock(event["end"], f"{item}.end"):
                raise ContractError("invalid_window", item)
        seen[run["run_id"]] = run
    # Stream canonical encoding to bound the escaped representation as well.
    size = 0
    for chunk in json.JSONEncoder(
        ensure_ascii=False, sort_keys=True, indent=2, allow_nan=False
    ).iterencode(data):
        size += len(chunk.encode("utf-8"))
        if size > LIMIT:
            raise ContractError("input_too_large", "$")
