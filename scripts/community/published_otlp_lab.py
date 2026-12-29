"""Check the published image against an isolated, real OpenTelemetry Collector."""

from __future__ import annotations

import json
import math
import os
import tempfile
import time
from pathlib import Path

from local_lab import FACTORY_IMAGE, DockerLab, arguments, docker, receipt, require

COLLECTOR = (
    "otel/opentelemetry-collector-contrib@"
    "sha256:e7c92c715f28ff142f3bcaccd4fc5603cf4c71276ef09954a38eb4038500a5a5"
)
CONFIG = """receivers:
  otlp:
    protocols:
      http:
        endpoint: 0.0.0.0:4318
exporters:
  file:
    path: /out/metrics.json
    flush_interval: 1s
service:
  pipelines:
    metrics:
      receivers: [otlp]
      exporters: [file]
"""
SEND = """
import json
from mcp_server.telemetry import start_health_metrics
from iaiops.core.governance.audit import get_engine
logged = get_engine().log(skill="otlp-local-lab", tool="synthetic", status="ok")
provider = start_health_metrics()
flushed = False
if provider is not None:
    try:
        flushed = provider.force_flush(timeout_millis=5000)
    finally:
        provider.shutdown()
print(json.dumps(dict(logged=bool(logged), enabled=provider is not None, flushed=flushed)))
"""
AUDIT_VALUES = {"iaiops.audit.events": 1, "iaiops.audit.errors": 0, "iaiops.audit.available": 1}
UPTIME = "iaiops.process.uptime"


def validate_metrics(payload):
    """Check every export independently, including data and attribute boundaries."""
    records = [json.loads(line) for line in payload.splitlines() if line.strip()]
    require(records, "Empty collector output")
    expected = {*AUDIT_VALUES, UPTIME}
    for record in records:
        groups = record["resourceMetrics"]
        require(len(groups) == 1, "Expected one health resource")
        group = groups[0]
        require(
            group["resource"]["attributes"]
            == [{"key": "service.name", "value": {"stringValue": "iaiops-margo"}}],
            "Unexpected resource attributes",
        )
        scopes = group["scopeMetrics"]
        require(len(scopes) == 1, "Expected one health instrumentation scope")
        scope = scopes[0]["scope"]
        require(
            scope.get("name") == "iaiops.edge.health" and not scope.get("attributes"),
            "Unexpected instrumentation scope",
        )
        metrics = scopes[0]["metrics"]
        require(
            len(metrics) == len(expected) and {m["name"] for m in metrics} == expected,
            "Missing, repeated or unexpected health metrics",
        )
        for metric in metrics:
            points = metric.get("gauge", {}).get("dataPoints", [])
            require(len(points) == 1, "Expected exactly one point in each gauge")
            point = points[0]
            require(
                not point.get("attributes") and not point.get("exemplars"),
                "Unexpected point attributes or exemplars",
            )
            name = metric["name"]
            if name == UPTIME:
                uptime = float(point["asDouble"])
                require(math.isfinite(uptime) and uptime >= 0, "Invalid uptime")
            else:
                require(
                    str(point.get("asInt")) == str(AUDIT_VALUES[name]),
                    f"Unexpected {name} for the synthetic audit row",
                )
    return {"collector_records": len(records), "metric_names": sorted(expected)}


def collect(lab, root, case, settings, enabled):
    # Use a fresh file and clean receiver shutdown for each case. A fixed sleep
    # cannot distinguish disabled export from a buffered or delayed write.
    output_directory = root / case
    output_directory.mkdir(mode=0o700)
    container = docker(
        "create",
        "--network",
        lab.name,
        *lab.labels,
        "--memory",
        "192m",
        "--user",
        f"{os.getuid()}:{os.getgid()}",
        "--cpus",
        "1",
        "--mount",
        f"type=bind,src={output_directory},dst=/out",
        COLLECTOR,
        "--config=/etc/otelcol-contrib/config.yaml",
    ).strip()
    docker("cp", str(root / "collector.yaml"), f"{container}:/etc/otelcol-contrib/config.yaml")
    docker("start", container)
    deadline = time.monotonic() + 20
    while "Everything is ready" not in docker("logs", container):
        require(
            json.loads(docker("inspect", container))[0]["State"]["Running"],
            "Collector exited before readiness",
        )
        require(time.monotonic() < deadline, "Collector readiness timeout")
        time.sleep(0.2)
    address = json.loads(docker("inspect", container))[0]["NetworkSettings"]["Networks"][lab.name][
        "IPAddress"
    ]
    result = json.loads(
        docker(
            "run",
            "--rm",
            "--network",
            lab.name,
            *lab.labels,
            "--read-only",
            "--tmpfs",
            "/tmp",  # nosec B108 - isolated container tmpfs
            "--security-opt",
            "no-new-privileges",
            "-e",
            "IAIOPS_HOME=/tmp/iaiops",
            *settings,
            "-e",
            f"OTEL_EXPORTER_OTLP_METRICS_ENDPOINT=http://{address}:4318/v1/metrics",
            "--entrypoint",
            "python",
            FACTORY_IMAGE,
            "-c",
            SEND,
        )
    )
    require(result["logged"] and result["enabled"] is enabled, "Unexpected telemetry state")
    require(not enabled or result["flushed"], "Metric flush failed")
    require(
        json.loads(docker("inspect", container))[0]["State"]["Running"],
        "Collector exited during the observation",
    )
    docker("stop", "--time", "10", container)
    state = json.loads(docker("inspect", container))[0]["State"]
    require(state["ExitCode"] == 0 and not state["OOMKilled"], "Collector did not drain cleanly")
    output = output_directory / "metrics.json"
    require(output.is_file(), "Collector output unavailable")
    payload = output.read_bytes()
    if enabled:
        return validate_metrics(payload)
    require(not payload, "Collector received data while export should be disabled")
    return {"collector_records": 0}


def main():
    args = arguments(__doc__)
    with (
        receipt(args.out, image=FACTORY_IMAGE, collector=COLLECTOR) as report,
        tempfile.TemporaryDirectory(prefix="iaiops-otlp-") as directory,
        DockerLab("published-otlp-lab", report) as lab,
    ):
        root = Path(directory)
        (root / "collector.yaml").write_text(CONFIG)
        docker("network", "create", "--internal", *lab.labels, lab.name)
        export = ("-e", "OTEL_METRICS_EXPORTER=otlp")
        for case, settings, enabled in [
            ("metrics_default_off", (), False),
            ("actual_collector_accepts_only_health_metrics", export, True),
            ("no_egress_suppresses_otlp", (*export, "-e", "IAIOPS_NO_EGRESS=1"), False),
        ]:
            details = collect(lab, root, case, settings, enabled)
            report["checks"].append(dict(case=case, passed=True, **details))


if __name__ == "__main__":
    main()
