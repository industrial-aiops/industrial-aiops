"""Hosted-runner-only SEAPATH timer/textfile/node_exporter synthetic lab."""

from __future__ import annotations

import argparse
import hashlib
import http.client
import importlib.util
import json
import os
import re
import subprocess
import sys
import tempfile
import time
from pathlib import Path

from seapath_freshness_review import classify

SOURCE_SHA = "fbfb2226f11c7adaa93374c88870672b7bbc908d946bcf154fe54b34c24d8ee1"


def samples(text):
    """Compare numeric samples despite exporter float/label-order normalization."""
    result = set()
    for line in text.splitlines():
        if not line or line.startswith("#"):
            continue
        match = re.fullmatch(r"([^\s{]+)(\{.*\})?\s+(\S+)", line)
        if match is None:
            raise ValueError("Unexpected metric sample")
        name, labels, value = match.groups()
        pairs = re.findall(r'(\w+)=("(?:[^"\\]|\\.)*")', labels or "")
        result.add(
            (name, tuple(sorted((key, json.loads(raw)) for key, raw in pairs)), float(value))
        )
    return result


def run(*args, check=True):
    return subprocess.run(args, check=check, capture_output=True, text=True, timeout=30)


def wait_for(predicate, seconds=12):
    deadline = time.monotonic() + seconds
    while time.monotonic() < deadline:
        if predicate():
            return
        time.sleep(0.1)
    raise RuntimeError("Bounded service observation timed out")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--source", type=Path, required=True)
    parser.add_argument("--exporter", type=Path, required=True)
    parser.add_argument("--out", type=Path, required=True)
    parser.add_argument("--execute", action="store_true")
    parser.add_argument("--lab-ack", action="store_true")
    args = parser.parse_args()
    if not (
        args.execute
        and args.lab_ack
        and os.environ.get("GITHUB_ACTIONS") == "true"
        and os.environ.get("RUNNER_ENVIRONMENT") == "github-hosted"
        and sys.platform == "linux"
    ):
        parser.error("Only an explicitly acknowledged disposable GitHub-hosted Linux runner")
    source = args.source.resolve()
    if hashlib.sha256(source.read_bytes()).hexdigest() != SOURCE_SHA:
        parser.error("Pinned upstream collector bytes differ")
    spec = importlib.util.spec_from_file_location("upstream_lvm", source)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    receipt = {"scope": "Real timer, collector and exporter; synthetic LVM reports", "checks": []}
    receipt["source_sha256"] = SOURCE_SHA
    receipt["exporter_sha256"] = hashlib.sha256(args.exporter.read_bytes()).hexdigest()
    receipt["max_age_seconds"] = 4
    receipt["physical_devices"] = False
    receipt["status"] = "ERROR"
    exporter = None
    name = f"iaiops-lvm-lab-{os.environ['GITHUB_RUN_ID']}-{os.getpid()}"
    service = Path(f"/run/systemd/system/{name}.service")
    timer = Path(f"/run/systemd/system/{name}.timer")
    with tempfile.TemporaryDirectory(prefix="iaiops-service-lab-") as directory:
        root = Path(directory)
        root.chmod(0o755)
        output = root / "metrics"
        output.mkdir()
        metrics = output / "lvm.prom"
        mode = root / "mode"
        mode.write_text("success")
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
        report_file = root / "reports.json"
        report_file.write_text(json.dumps(reports))
        fake = root / "lvm"
        fake.write_text(
            f"#!{sys.executable}\nimport json, sys\nfrom pathlib import Path\n"
            f"if Path({str(mode)!r}).read_text() != 'success': sys.exit(1)\n"
            f"print(json.dumps(json.loads(Path({str(report_file)!r}).read_text())[sys.argv[1]]))\n"
        )
        fake.chmod(0o755)
        user = run("id", "-un").stdout.strip()
        unit = root / "unit"
        unit.write_text(
            f"[Service]\nType=oneshot\nUser={user}\n"
            f"Environment=PATH={root}:/usr/bin:/bin\n"
            f"ExecStart={sys.executable} {source} --output {metrics} --timeout 2\n"
            "NoNewPrivileges=yes\nPrivateDevices=yes\nProtectSystem=strict\n"
            f"ReadWritePaths={output}\n"
        )
        timer_file = root / "timer"
        timer_file.write_text(
            f"[Timer]\nOnActiveSec=200ms\nOnUnitActiveSec=1s\nAccuracySec=100ms\nUnit={name}.service\n"
        )

        def record(label, expected):
            text = metrics.read_text()
            age = time.time() - metrics.stat().st_mtime
            state, _ = classify(text, age, 4)
            connection = http.client.HTTPConnection("127.0.0.1", 19100, timeout=3)
            try:
                connection.request("GET", "/metrics")
                response = connection.getresponse()
                assert response.status == 200
                scraped = response.read().decode()
            finally:
                connection.close()
            assert samples(text) <= samples(scraped), "Exporter did not serve collector samples"
            assert state == expected, (label, state, age)
            numeric = "seapath_lvm_vg_size_bytes{" in text
            if expected == "collection_failed":
                assert not numeric, "Old numeric observations survived failed collection"
            receipt["checks"].append(
                dict(case=label, state=state, age_seconds=age, numeric_present=numeric)
            )

        try:
            run("sudo", "install", "-m", "644", str(unit), str(service))
            run("sudo", "install", "-m", "644", str(timer_file), str(timer))
            run("sudo", "systemctl", "daemon-reload")
            exporter = subprocess.Popen(
                [
                    str(args.exporter.resolve()),
                    "--collector.disable-defaults",
                    "--collector.textfile",
                    f"--collector.textfile.directory={output}",
                    "--web.listen-address=127.0.0.1:19100",
                ],
                stdout=subprocess.DEVNULL,
                stderr=subprocess.DEVNULL,
            )
            run("sudo", "systemctl", "start", timer.name)
            wait_for(lambda: metrics.exists())
            record("timer_success", "fresh_observation")
            mode.write_text("failure")
            wait_for(lambda: "seapath_lvm_collect_success 0\n" in metrics.read_text())
            record("command_failure", "collection_failed")
            mode.write_text("success")
            wait_for(lambda: "seapath_lvm_collect_success 1\n" in metrics.read_text())
            record("timer_recovery", "fresh_observation")
            run("sudo", "systemctl", "stop", timer.name, service.name)
            time.sleep(4.5)
            record("timer_stopped_old_success", "stale")
            before = metrics.read_bytes(), metrics.stat().st_mtime_ns
            output.chmod(0o555)
            result = run("sudo", "systemctl", "start", service.name, check=False)
            assert result.returncode != 0, "Read-only output unexpectedly writable"
            assert before == (metrics.read_bytes(), metrics.stat().st_mtime_ns)
            record("atomic_replace_refused_old_file", "stale")
            output.chmod(0o755)
            run("sudo", "systemctl", "reset-failed", service.name)
            run("sudo", "systemctl", "start", service.name)
            record("output_recovery", "fresh_observation")
            receipt["status"] = "PASS"
        finally:
            output.chmod(0o755)
            run("sudo", "systemctl", "stop", timer.name, service.name, check=False)
            run("sudo", "systemctl", "reset-failed", service.name, check=False)
            run("sudo", "rm", "-f", str(timer), str(service))
            run("sudo", "systemctl", "daemon-reload")
            if exporter:
                exporter.terminate()
                exporter.wait(timeout=10)
            receipt["cleanup"] = not service.exists() and not timer.exists()
            with args.out.open("x") as stream:
                json.dump(receipt, stream, indent=2)
                stream.write("\n")


if __name__ == "__main__":
    main()
