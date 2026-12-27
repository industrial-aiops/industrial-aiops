"""Prepare or send synthetic readings to an isolated loopback Fledge HTTP south plugin."""

from __future__ import annotations

import argparse
import hashlib
import ipaddress
import json
import math
import time
import urllib.error
import urllib.parse
import urllib.request
from datetime import datetime, timezone
from pathlib import Path

VALUES = [50.0, 87.3, 50.0, 91.7, 50.0]


def parse_values(text):
    values = json.loads(text)
    if not isinstance(values, list) or not 1 <= len(values) <= 64:
        raise ValueError("Declare an array of 1 to 64 synthetic numeric values")
    if any(
        isinstance(v, bool) or not isinstance(v, (int, float)) or not math.isfinite(v)
        for v in values
    ):
        raise ValueError("Only finite numeric fixture values are accepted")
    return values


def validate_url(url):
    target = urllib.parse.urlsplit(url)
    if (
        target.scheme not in {"http", "https"}
        or target.username
        or target.password
        or target.query
        or target.fragment
        or not target.hostname
    ):
        raise ValueError("Use an HTTP(S) lab endpoint without credentials, query or fragment")
    try:
        loopback = ipaddress.ip_address(target.hostname).is_loopback
    except ValueError:
        loopback = False
    if not loopback:
        raise ValueError(
            "Use a literal loopback address or an SSH tunnel; no remote equipment endpoint"
        )


class NoRedirect(urllib.request.HTTPRedirectHandler):
    def redirect_request(self, req, fp, code, msg, headers, newurl):
        raise ValueError("Lab ingestion must not redirect to another endpoint")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--url", required=True)
    parser.add_argument("--out", type=Path, required=True)
    parser.add_argument("--interval-s", type=float, default=5)
    parser.add_argument(
        "--values", default=json.dumps(VALUES), help="JSON array for a declared window/input plan"
    )
    parser.add_argument("--execute", action="store_true")
    parser.add_argument("--lab-ack", action="store_true")
    args = parser.parse_args()
    validate_url(args.url)
    values = parse_values(args.values)
    if not math.isfinite(args.interval_s) or not 1 <= args.interval_s <= 120:
        parser.error("Declare a finite interval between 1 and 120 seconds")
    if args.execute and not args.lab_ack:
        parser.error("Execution writes synthetic lab storage; requires --lab-ack")
    report = dict(
        scope="Synthetic HTTP south readings, no PLC/control writes",
        status="prepared",
        url=args.url,
        values=values,
        interval_s=args.interval_s,
        receipts=[],
    )
    # Reserve evidence before any HTTP request. Never overwrite a previous run.
    with args.out.open("x") as stream:
        try:
            if args.execute:
                opener = urllib.request.build_opener(urllib.request.ProxyHandler({}), NoRedirect())
                for index, value in enumerate(values):
                    # Standalone helper also runs on Ubuntu 22.04's Python 3.10.
                    timestamp = datetime.now(timezone.utc).strftime(  # noqa: UP017
                        "%Y-%m-%dT%H:%M:%S.%fZ"
                    )
                    body = json.dumps(
                        [
                            dict(
                                timestamp=timestamp,
                                asset="iaiops_lab",
                                readings=dict(value=value),
                            )
                        ]
                    ).encode()
                    request = urllib.request.Request(
                        args.url,
                        data=body,
                        method="POST",
                        headers={"Content-Type": "application/json"},
                    )
                    with opener.open(request, timeout=15) as response:
                        response_body = response.read(1_048_577)
                        if len(response_body) > 1_048_576:
                            raise ValueError("Unexpectedly large lab response")
                        receipt = dict(
                            index=index,
                            value=value,
                            source_timestamp=timestamp,
                            request_sha256=hashlib.sha256(body).hexdigest(),
                            http_status=response.status,
                            response_sha256=hashlib.sha256(response_body).hexdigest(),
                        )
                        report["receipts"].append(receipt)
                        if not 200 <= response.status < 300:
                            raise ValueError("Ingestion did not succeed")
                    if index != len(values) - 1:
                        time.sleep(args.interval_s)
                report["status"] = "readings_sent_callbacks_not_yet_verified"
        except (OSError, ValueError) as exc:
            report["status"] = "blocked_or_partial"
            report["error_type"] = type(exc).__name__
            raise
        finally:
            json.dump(report, stream, indent=2)
            stream.write("\n")
    print(report["status"])


if __name__ == "__main__":
    main()
