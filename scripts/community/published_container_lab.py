"""Exercise the published factory image with owned, network-isolated state."""

from __future__ import annotations

import argparse
import asyncio
import json
import os
import secrets
import subprocess
from pathlib import Path

from mcp import ClientSession, StdioServerParameters
from mcp.client.stdio import stdio_client

IMAGE = (
    "ghcr.io/industrial-aiops/iaiops@"
    "sha256:37543749590665e3897be8235a3e4b05dae3559eb66fa4c89203635bd5f81be4"
)
LABEL = "io.iaiops.scope=published-runtime-lab"


def docker(*args):
    return subprocess.check_output(["docker", *args], text=True, timeout=60)


async def probe(volume, report):
    options = [
        "run",
        "--rm",
        "-i",
        "--label",
        LABEL,
        "--network",
        "none",
        "--read-only",
        "--tmpfs",
        "/tmp",  # nosec B108 - isolated container tmpfs, never a host temporary path
        "--security-opt",
        "no-new-privileges",
        "--user",
        "10001:10001",
        "-v",
        f"{volume}:/home/iaiops/.iaiops",
    ]
    initial = """
import os
from pathlib import Path
from iaiops.core.governance.audit import get_engine
home = Path(os.environ['IAIOPS_HOME'])
assert os.getuid() == 10001 and not os.access('/usr', os.W_OK)
assert home.stat().st_mode & 0o777 == 0o700
assert get_engine().log(skill='published-runtime-lab', tool='persistent-marker', status='ok')
(home / 'runtime-lab-marker').write_text('synthetic local marker')
print('created audit row and marker')
"""
    docker(*options, "--entrypoint", "python", IMAGE, "-c", initial)
    report["checks"].append({"case": "immutable_nonroot_audit_write", "passed": True})
    parameters = StdioServerParameters(command="docker", args=[*options, IMAGE])
    async with stdio_client(parameters) as (read, write), ClientSession(read, write) as session:
        await session.initialize()
        tools = (await session.list_tools()).tools
        assert "modbus_list_templates" in {tool.name for tool in tools}
        result = await session.call_tool("modbus_list_templates", {})
        assert not result.isError and result.content
        report["checks"].append(
            {"case": "mcp_initialize_list_and_tool_call", "passed": True, "tool_count": len(tools)}
        )
    recovery = """
import json, os
from pathlib import Path
from iaiops.core.governance.audit import get_engine
marker = Path(os.environ['IAIOPS_HOME']) / 'runtime-lab-marker'
assert marker.read_text() == 'synthetic local marker'
engine = get_engine()
rows = engine.query(skill='published-runtime-lab', tool='persistent-marker')
assert len(rows) == 1
assert engine.verify_chain()['ok']
print(json.dumps({'case': 'restart_persistent_marker_and_audit_chain', 'passed': True}))
"""
    report["checks"].append(
        json.loads(docker(*options, "--entrypoint", "python", IMAGE, "-c", recovery))
    )


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--execute", action="store_true")
    parser.add_argument("--lab-ack", action="store_true")
    parser.add_argument("--out", type=Path, required=True)
    args = parser.parse_args()
    if not args.execute or not args.lab_ack:
        parser.error("Requires --execute --lab-ack for owned disposable Docker resources")
    with args.out.open("x") as output:
        report = {"status": "ERROR", "image": IMAGE, "checks": []}
        volume = f"iaiops-runtime-lab-{os.getpid()}-{secrets.token_hex(4)}"
        created = False
        try:
            docker("volume", "create", "--label", LABEL, volume)
            metadata = json.loads(docker("volume", "inspect", volume))[0]
            if metadata["Labels"].get("io.iaiops.scope") != "published-runtime-lab":
                raise RuntimeError("Refusing to use an unowned volume")
            created = True
            asyncio.run(asyncio.wait_for(probe(volume, report), timeout=150))
            report["status"] = "PASS"
        finally:
            if created:
                metadata = json.loads(docker("volume", "inspect", volume))[0]
                assert metadata["Labels"].get("io.iaiops.scope") == "published-runtime-lab"
                docker("volume", "rm", volume)
            report["cleanup"] = True
            output.write(json.dumps(report, indent=2) + "\n")


if __name__ == "__main__":
    main()
