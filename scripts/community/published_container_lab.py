"""Exercise the published factory image with owned, network-isolated state."""

from __future__ import annotations

import asyncio
import json
import os

from local_lab import FACTORY_IMAGE, DockerLab, arguments, docker, receipt, require
from mcp import ClientSession, StdioServerParameters
from mcp.client.stdio import stdio_client

INITIAL = """
import json, os, stat
from pathlib import Path
from iaiops.core.governance.audit import get_engine
home = Path(os.environ["IAIOPS_HOME"])
logged = get_engine().log(skill="published-runtime-lab", tool="persistent-marker", status="ok")
(home / "runtime-lab-marker").write_text("synthetic local marker")
print(json.dumps(dict(uid=os.getuid(), read_only=bool(os.statvfs("/").f_flag & os.ST_RDONLY),
                      mode=oct(stat.S_IMODE(home.stat().st_mode)), logged=bool(logged))))
"""

RECOVERY = """
import json, os
from pathlib import Path
from iaiops.core.governance.audit import get_engine
marker = Path(os.environ["IAIOPS_HOME"]) / "runtime-lab-marker"
engine = get_engine()
rows = engine.query(skill="published-runtime-lab", tool="persistent-marker", status="ok")
print(json.dumps(dict(marker=marker.read_text(), rows=len(rows), chain=engine.verify_chain())))
"""


async def mcp_probe(options):
    # Keep the SDK's Docker CLI on the same daemon as the state and cleanup commands.
    env = {key: value for key, value in os.environ.items() if key.startswith("DOCKER_")}
    params = StdioServerParameters(command="docker", args=[*options, FACTORY_IMAGE], env=env)
    async with stdio_client(params) as (read, write), ClientSession(read, write) as session:
        await session.initialize()
        tools = (await session.list_tools()).tools
        require("modbus_list_templates" in {tool.name for tool in tools}, "Missing Modbus tool")
        result = await session.call_tool("modbus_list_templates", {})
        require(not result.isError and result.content, "Template tool failed")
        data = result.structuredContent or json.loads(result.content[0].text)
        templates = data.get("templates") if isinstance(data, dict) else None
        require(
            isinstance(templates, list)
            and templates
            and all(item.get("name") for item in templates),
            "Template tool returned no named templates",
        )
        return {"tool_count": len(tools), "template_count": len(templates)}


def probe(lab, report):
    volume = docker("volume", "create", *lab.labels).strip()
    # Let the image select the user so a regression to root is observable.
    options = [
        "run",
        "--rm",
        "-i",
        *lab.labels,
        "--network",
        "none",
        "--read-only",
        "--tmpfs",
        "/tmp",  # nosec B108 - isolated container tmpfs
        "--security-opt",
        "no-new-privileges",
        "--volume",
        f"{volume}:/home/iaiops/.iaiops",
    ]

    def inspect_state(source):
        return json.loads(docker(*options, "--entrypoint", "python", FACTORY_IMAGE, "-c", source))

    initial = inspect_state(INITIAL)
    require(initial["uid"] == 10001 and initial["read_only"], "Unexpected user or root filesystem")
    require(
        initial["mode"] == "0o700" and initial["logged"], "Audit storage unavailable or exposed"
    )
    checks = report["checks"]
    checks.append(dict(case="immutable_nonroot_audit_write", passed=True, **initial))
    result = asyncio.run(asyncio.wait_for(mcp_probe(options), timeout=90))
    checks.append(dict(case="mcp_initialize_list_and_tool_call", passed=True, **result))
    recovery = inspect_state(RECOVERY)
    require(recovery["marker"] == "synthetic local marker", "Marker did not persist")
    require(recovery["rows"] == 1, "Audit marker missing or duplicated")
    chain = recovery["chain"]
    require(
        chain["ok"] and chain["checked"] >= 1 and chain["unhashed"] == 0,
        "Audit chain is empty, incomplete, or invalid",
    )
    checks.append(
        dict(
            case="restart_persistent_marker_and_audit_chain",
            passed=True,
            checked_rows=chain["checked"],
        )
    )


def main():
    args = arguments(__doc__)
    with (
        receipt(args.out, image=FACTORY_IMAGE) as report,
        DockerLab("published-runtime-lab", report) as lab,
    ):
        probe(lab, report)


if __name__ == "__main__":
    main()
