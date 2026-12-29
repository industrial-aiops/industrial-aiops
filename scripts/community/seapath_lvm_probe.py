"""Run the real upstream LVM textfile script with synthetic LVM command reports."""

from __future__ import annotations

import argparse
import hashlib
import importlib.util
import json
import os
import subprocess
import sys
import tempfile
from pathlib import Path

SOURCE_SHA256 = "fbfb2226f11c7adaa93374c88870672b7bbc908d946bcf154fe54b34c24d8ee1"


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--source", type=Path, required=True)
    parser.add_argument("--out", type=Path, required=True)
    args = parser.parse_args()
    source = args.source.resolve()
    if hashlib.sha256(source.read_bytes()).hexdigest() != SOURCE_SHA256:
        parser.error(
            "Expected the pinned b7bc456 upstream script; do not execute an unreviewed source"
        )
    spec = importlib.util.spec_from_file_location("upstream_lvm", source)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    cases = []
    with tempfile.TemporaryDirectory(prefix="iaiops-lvm-") as directory:
        root = Path(directory)
        reports = {}
        for command, fields, key in [
            ("vgs", module.VG_FIELDS, "vg"),
            ("pvs", module.PV_FIELDS, "pv"),
            ("lvs", module.LV_FIELDS, "lv"),
        ]:
            row = dict.fromkeys(fields, "1")
            row.update(vg_name="fixture-vg", pv_name="fixture-pv", lv_name="fixture-lv")
            if command == "lvs":
                row.update(lv_health_status="", segtype="linear", origin="", pool_lv="")
            reports[command] = {"report": [{key: [row]}]}
        fixtures = root / "reports.json"
        fixtures.write_text(json.dumps(reports))
        fake = root / "lvm"
        fake.write_text(
            f"#!{sys.executable}\n"
            "import json, os, sys, time\n"
            "mode = os.environ['IAIOPS_LVM_FIXTURE_MODE']\n"
            "if mode == 'timeout': time.sleep(10)\n"
            "if mode == 'failure': sys.exit(1)\n"
            "print(json.dumps(json.load(open(os.environ['IAIOPS_LVM_FIXTURE_FILE']))[sys.argv[1]]))\n"
        )
        fake.chmod(0o700)
        metrics = root / "metrics.prom"
        env = dict(os.environ, PATH=f"{root}{os.pathsep}{os.environ.get('PATH', '')}")
        env["IAIOPS_LVM_FIXTURE_FILE"] = str(fixtures)
        for mode in ["success", "failure", "success", "timeout"]:
            env["IAIOPS_LVM_FIXTURE_MODE"] = mode
            result = subprocess.run(
                [sys.executable, str(source), "--output", str(metrics), "--timeout", "3"],
                env=env,
                capture_output=True,
                text=True,
                timeout=15,
            )
            text = metrics.read_text()
            success = mode == "success"
            if result.returncode != (0 if success else 1):
                raise RuntimeError(result.stderr)
            if f"seapath_lvm_collect_success {int(success)}\n" not in text:
                raise RuntimeError("Missing collection result")
            if ("seapath_lvm_vg_size_bytes{" in text) != success:
                raise RuntimeError("Stale figures retained, or fixture values absent")
            cases.append(dict(mode=mode, returncode=result.returncode, metrics=text))
    report = {
        "scope": "Real upstream script; synthetic LVM executable/reports; no SEAPATH host",
        "source_sha256": hashlib.sha256(source.read_bytes()).hexdigest(),
        "cases": cases,
        "limits": "Timer, node_exporter scraping and stale-file age alerts are not validated",
    }
    with args.out.open("x") as stream:
        json.dump(report, stream, indent=2)
        stream.write("\n")
    print("4 synthetic command/report cases passed")


if __name__ == "__main__":
    main()
