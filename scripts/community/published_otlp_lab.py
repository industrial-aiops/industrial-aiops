"""Published image to a real OTLP collector on an owned internal Docker network."""

from __future__ import annotations

import argparse
import json
import os
import subprocess
import tempfile
import time
from pathlib import Path

from published_container_lab import IMAGE

COLLECTOR = (
    "otel/opentelemetry-collector-contrib@"
    "sha256:e7c92c715f28ff142f3bcaccd4fc5603cf4c71276ef09954a38eb4038500a5a5"
)
SCOPE = "published-otlp-lab"
LABEL = f"io.iaiops.scope={SCOPE}"


def docker(*args):
    return subprocess.check_output(
        ["docker", *args], text=True, stderr=subprocess.STDOUT, timeout=45
    )


def run(root, name, report):
    output_directory = root / "collector-output"
    output_directory.mkdir(mode=0o700)
    config = root / "collector.yaml"
    config.write_text(
        "receivers:\n  otlp:\n    protocols:\n      http:\n"
        "        endpoint: 0.0.0.0:4318\nexporters:\n  file:\n"
        "    path: /out/metrics.json\n    flush_interval: 1s\nservice:\n"
        "  pipelines:\n    metrics:\n      receivers: [otlp]\n      exporters: [file]\n"
    )
    docker("network", "create", "--internal", "--label", LABEL, name)
    created = False
    try:
        docker(
            "create",
            "--name",
            name,
            "--network",
            name,
            "--network-alias",
            "collector",
            "--label",
            LABEL,
            "--memory",
            "192m",
            "--user",
            f"{os.getuid()}:{os.getgid()}",
            "--cpus",
            "1",
            "--tmpfs",
            "/tmp:rw,mode=1777",  # nosec B108 - private collector container tmpfs
            "--mount",
            f"type=bind,src={output_directory},dst=/out",
            COLLECTOR,
            "--config=/etc/otelcol-contrib/config.yaml",
        )
        created = True
        docker("cp", str(config), f"{name}:/etc/otelcol-contrib/config.yaml")
        docker("start", name)
        deadline = time.monotonic() + 20
        while "Everything is ready" not in docker("logs", name):
            assert json.loads(docker("inspect", name))[0]["State"]["Running"], docker("logs", name)
            if time.monotonic() >= deadline:
                raise RuntimeError("Collector readiness timeout")
            time.sleep(0.2)
        address = json.loads(docker("inspect", name))[0]["NetworkSettings"]["Networks"][name][
            "IPAddress"
        ]

        def send(mode, no_egress=False):
            code = (
                "from mcp_server.telemetry import start_health_metrics; "
                "from iaiops.core.governance.audit import get_engine; "
                "assert get_engine().log(skill='otlp-local-lab',tool='synthetic',status='ok'); "
                "provider=start_health_metrics(); "
                f"assert (provider is not None) == {mode == 'otlp' and not no_egress}; "
                "assert provider is None or provider.force_flush(timeout_millis=5000); "
                "provider is None or provider.shutdown()"
            )
            output = docker(
                "run",
                "--rm",
                "--network",
                name,
                "--label",
                LABEL,
                "--read-only",
                "--tmpfs",
                "/tmp",  # nosec B108 - isolated container tmpfs
                "--user",
                "10001:10001",
                "--security-opt",
                "no-new-privileges",
                "-e",
                "IAIOPS_HOME=/tmp/iaiops",
                "-e",
                f"OTEL_METRICS_EXPORTER={mode}",
                "-e",
                f"IAIOPS_NO_EGRESS={int(no_egress)}",
                "-e",
                f"OTEL_EXPORTER_OTLP_METRICS_ENDPOINT=http://{address}:4318/v1/metrics",
                "--entrypoint",
                "python",
                IMAGE,
                "-c",
                code,
            )
            if output.strip():
                print(output, flush=True)

        def received():
            destination = output_directory / "metrics.json"
            return destination.read_bytes() if destination.exists() else b""

        send("none")
        time.sleep(1.2)
        assert not received()
        report["checks"].append({"case": "metrics_default_off", "passed": True})
        send("otlp")
        time.sleep(1.2)
        accepted = received()
        documents = [json.loads(line) for line in accepted.splitlines() if line.strip()]
        groups = [group for doc in documents for group in doc["resourceMetrics"]]
        metrics = [
            metric
            for group in groups
            for scope in group["scopeMetrics"]
            for metric in scope["metrics"]
        ]
        names = {metric["name"] for metric in metrics}
        report["observed_metric_names"] = sorted(names)
        report["collector_records"] = len(documents)
        assert names == {
            "iaiops.process.uptime",
            "iaiops.audit.events",
            "iaiops.audit.errors",
            "iaiops.audit.available",
        }
        for group in groups:
            assert group["resource"]["attributes"] == [
                {"key": "service.name", "value": {"stringValue": "iaiops-margo"}}
            ]
        for metric in metrics:
            for key in ("gauge", "sum"):
                for point in metric.get(key, {}).get("dataPoints", []):
                    assert not point.get("attributes")
        report["checks"].append(
            {
                "case": "actual_collector_accepts_only_health_metrics",
                "passed": True,
                "metric_names": sorted(names),
            }
        )
        send("otlp", no_egress=True)
        time.sleep(1.2)
        assert received() == accepted
        report["checks"].append({"case": "no_egress_suppresses_otlp", "passed": True})
    finally:
        if created:
            assert (
                json.loads(docker("inspect", name))[0]["Config"]["Labels"]["io.iaiops.scope"]
                == SCOPE
            )
            docker("rm", "-f", name)
        assert (
            json.loads(docker("network", "inspect", name))[0]["Labels"]["io.iaiops.scope"] == SCOPE
        )
        docker("network", "rm", name)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--execute", action="store_true")
    parser.add_argument("--lab-ack", action="store_true")
    parser.add_argument("--out", type=Path, required=True)
    args = parser.parse_args()
    if not args.execute or not args.lab_ack:
        parser.error("Requires --execute --lab-ack for owned disposable Docker resources")
    report = {"status": "ERROR", "image": IMAGE, "collector": COLLECTOR, "checks": []}
    with args.out.open("x") as output:
        try:
            with tempfile.TemporaryDirectory(prefix="iaiops-otlp-") as directory:
                run(Path(directory), f"iaiops-otlp-lab-{os.getpid()}", report)
            report["status"] = "PASS"
            report["cleanup"] = True
        finally:
            output.write(json.dumps(report, indent=2) + "\n")


if __name__ == "__main__":
    main()
