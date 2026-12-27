"""Summarize local JUnit timings; preserve the test command's failure separately."""

from __future__ import annotations

import argparse
import html
import json
import math
from pathlib import Path
from xml.etree import ElementTree


def summarize(directory: Path) -> dict:
    files = sorted(directory.glob("*.xml"))
    if not files:
        raise ValueError("No JUnit timing files were produced")
    cases = []
    for path in files:
        if path.stat().st_size > 50_000_000:
            raise ValueError("JUnit file exceeds 50 MB")
        raw = path.read_bytes().decode("utf-8")
        if "\0" in raw or "<!DOCTYPE" in raw or "<!ENTITY" in raw:
            raise ValueError("DTD/entity declarations are not supported")
        # Only bounded local UTF-8 JUnit is accepted; declarations/entities are rejected.
        tree = ElementTree.fromstring(raw)  # nosec B314
        for node in tree.iter("testcase"):
            duration = float(node.get("time", "0"))
            if not math.isfinite(duration) or duration < 0:
                raise ValueError("Invalid JUnit duration")
            state = (
                "failed"
                if node.find("failure") is not None or node.find("error") is not None
                else "skipped"
                if node.find("skipped") is not None
                else "passed"
            )
            cases.append(
                {
                    "name": f"{node.get('classname', '')}::{node.get('name', '')}",
                    "seconds": duration,
                    "state": state,
                    "report": path.name,
                }
            )
    return {
        "reports": len(files),
        "tests": len(cases),
        "passed": sum(c["state"] == "passed" for c in cases),
        "failed": sum(c["state"] == "failed" for c in cases),
        "skipped": sum(c["state"] == "skipped" for c in cases),
        "test_seconds": round(sum(c["seconds"] for c in cases), 3),
        "slowest": sorted(cases, key=lambda row: (-row["seconds"], row["name"]))[:30],
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("directory", type=Path)
    args = parser.parse_args()
    report = summarize(args.directory)
    (args.directory / "timings.json").write_text(json.dumps(report, indent=2) + "\n")
    print(
        f"## Test timings\n\n{report['tests']} cases: {report['passed']} passed, "
        f"{report['failed']} failed, {report['skipped']} skipped.\n"
    )
    print("Case time includes setup/call/teardown; it is not wall-clock workflow time.\n")
    print("| Slowest cases | Seconds | State |\n|---|---:|---|")
    for case in report["slowest"]:
        name = html.escape(case["name"]).replace("|", "&#124;").replace("\n", " ")
        print(f"| {name} | {case['seconds']:.3f} | {case['state']} |")


if __name__ == "__main__":
    main()
