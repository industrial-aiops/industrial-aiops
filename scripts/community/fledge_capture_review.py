"""Check a real capture-plugin receipt against operator-declared expected cases."""

from __future__ import annotations

import argparse
import hashlib
import json
import re
from pathlib import Path


def check(records, specification):
    expected = specification["cases"]
    if not expected or not records:
        raise ValueError("Non-empty expected cases and actual callback records are required")
    rows = []
    for record in records:
        if record.get("kind") != "actual_plugin_callback":
            raise ValueError("Input is not a capture-plugin callback record")
        if record.get("encoding") != "latin1-bytes":
            raise ValueError("Missing or unsupported raw-byte encoding")
        if record.get("notification") != specification["notification"]:
            raise ValueError("Unexpected notification name")
        raw = record["reason_raw"]
        if record.get("encoding") == "latin1-bytes":
            raw = raw.encode("latin1").decode("utf-8", errors="strict")
        reason = json.loads(raw)
        if not isinstance(reason, dict):
            raise ValueError("Reason must be a JSON object")
        rows.append((record, reason))
    matches, position = [], 0
    for case in expected:
        found = None
        while position < len(rows):
            index = position
            record, reason = rows[position]
            position += 1
            if reason.get("reason") != case["reason"]:
                continue
            value = reason
            try:
                for key in case["value_path"]:
                    value = value[key]
            except (KeyError, TypeError):
                continue
            if isinstance(value, bool) != isinstance(case["value"], bool):
                continue
            if value == case["value"]:
                found = dict(
                    case=case["name"],
                    record_index=index,
                    received_unix_ms=record["received_unix_ms"],
                )
                break
        if found is None:
            raise ValueError(f"No ordered callback matching case {case['name']}")
        matches.append(found)
    return matches


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--capture", type=Path, required=True)
    parser.add_argument("--expected", type=Path, required=True)
    parser.add_argument("--versions", type=Path, required=True)
    parser.add_argument("--out", type=Path, required=True)
    args = parser.parse_args()
    versions = json.loads(args.versions.read_text())
    for field in ["core", "notification_service", "rule_plugin", "capture_plugin_sha256"]:
        if not versions.get(field) or versions[field] == "RECORD_ME":
            parser.error(f"Record the actual {field} before claiming a result")
    if not re.fullmatch(r"[0-9a-f]{64}", versions["capture_plugin_sha256"]):
        parser.error("Record the installed plugin binary's SHA-256")
    records = [json.loads(line) for line in args.capture.read_text().splitlines() if line.strip()]
    matches = check(records, json.loads(args.expected.read_text()))
    result = dict(
        scope="Captured plugin callbacks; service loading needs separate receipts",
        versions=versions,
        matches=matches,
        capture_sha256=hashlib.sha256(args.capture.read_bytes()).hexdigest(),
        expected_sha256=hashlib.sha256(args.expected.read_bytes()).hexdigest(),
        limits="Caller-supplied files do not prove who loaded the plugin or source clock accuracy",
    )
    with args.out.open("x") as stream:
        json.dump(result, stream, indent=2)
        stream.write("\n")
    print(f"{len(matches)} ordered callback cases matched; retain service-load evidence")


if __name__ == "__main__":
    main()
