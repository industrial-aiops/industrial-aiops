"""Top-level Typer app: assembles sub-apps and top-level commands."""

from __future__ import annotations

from typing import Annotated

import typer

from iaiops.cli._common import no_audit
from iaiops.cli._govern import govern_app
from iaiops.cli.analytics import analytics_app
from iaiops.cli.approve import approve_cmd
from iaiops.cli.audit import audit_app
from iaiops.cli.bacnet import bacnet_app
from iaiops.cli.baseline import baseline_app
from iaiops.cli.case import case_app
from iaiops.cli.collect import collect_app
from iaiops.cli.compliance import compliance_app, historian_app
from iaiops.cli.diagnostic_card import diagnostic_card_cmd
from iaiops.cli.diagnostics import diag_app
from iaiops.cli.doctor import doctor_cmd
from iaiops.cli.eip import eip_app
from iaiops.cli.ethercat import ethercat_app
from iaiops.cli.export import export_cmd
from iaiops.cli.fins import fins_app
from iaiops.cli.hart import hart_app
from iaiops.cli.historian import coverage_cmd, query_cmd
from iaiops.cli.init import init_cmd
from iaiops.cli.investigate import investigate_app
from iaiops.cli.iolink import iolink_app
from iaiops.cli.knowledge import knowledge_app
from iaiops.cli.mc import mc_app
from iaiops.cli.meter import meter_app
from iaiops.cli.metrics import metrics_app
from iaiops.cli.modbus import modbus_app
from iaiops.cli.mqtt import mqtt_app
from iaiops.cli.mtconnect import mtconnect_app
from iaiops.cli.oee import oee_app
from iaiops.cli.onboard import onboard_app
from iaiops.cli.opcua import opcua_app
from iaiops.cli.pdm_evaluation import pdm_evaluation_app
from iaiops.cli.profinet import profinet_app
from iaiops.cli.program import program_app
from iaiops.cli.readiness import readiness_cmd
from iaiops.cli.relations import relations_app
from iaiops.cli.reset import reset_cmd
from iaiops.cli.s7 import s7_app
from iaiops.cli.scan import scan_app
from iaiops.cli.secret import secret_app
from iaiops.cli.sensor import sensor_app
from iaiops.cli.serial import serial_app
from iaiops.cli.shift_brief import shift_brief_cmd
from iaiops.cli.store import store_app
from iaiops.cli.tags import tags_app
from iaiops.cli.verify import verify_app

app = typer.Typer(
    name="iaiops",
    help="Governed, vendor-neutral OT data tap + intelligent troubleshooting for "
    "AI agents across every supported field protocol (`iaiops protocols` lists them) + OEE/asset "
    "analytics. Read-first; writes are MOC-gated.",
    no_args_is_help=True,
)


def _version_callback(value: bool) -> None:
    if value:
        from iaiops import __version__

        typer.echo(f"iaiops {__version__}")
        raise typer.Exit()


@app.callback()
def _root(
    version: Annotated[
        bool,
        typer.Option(
            "--version",
            "-V",
            help="Print the installed version and exit.",
            callback=_version_callback,
            is_eager=True,
        ),
    ] = False,
) -> None:
    """Nothing to do here — this exists so `--version` has somewhere to live.

    There was no way to ask this tool what version it is. Not `--version`, not a
    `version` command, not `doctor`. For a product whose first iron rule is that
    the supported version of every connector is a first-class fact, the first
    question of every support conversation was unanswerable from the tool — and
    on an air-gapped plant network you cannot go and look it up.
    """


app.add_typer(opcua_app, name="opcua")
app.add_typer(modbus_app, name="modbus")
app.add_typer(s7_app, name="s7")
app.add_typer(mc_app, name="mc")
app.add_typer(fins_app, name="fins")
app.add_typer(mtconnect_app, name="mtconnect")
app.add_typer(mqtt_app, name="mqtt")
app.add_typer(eip_app, name="eip")
app.add_typer(ethercat_app, name="ethercat")
app.add_typer(profinet_app, name="profinet")
app.add_typer(bacnet_app, name="bacnet")
app.add_typer(hart_app, name="hart")
app.add_typer(iolink_app, name="iolink")
app.add_typer(diag_app, name="diag")
app.add_typer(analytics_app, name="analytics")
app.add_typer(program_app, name="program")
app.add_typer(secret_app, name="secret")
app.add_typer(audit_app, name="audit")
# Historian READ side (A7) lives in iaiops/cli/historian.py; registered onto
# the same `iaiops historian` app as the write side (`push`).
historian_app.command("query")(query_cmd)
historian_app.command("coverage")(coverage_cmd)
app.add_typer(historian_app, name="historian")
app.add_typer(metrics_app, name="metrics")
app.add_typer(baseline_app, name="baseline")
app.command("init")(init_cmd)
app.command("export")(export_cmd)
app.command("approve")(approve_cmd)
app.command("doctor")(doctor_cmd)
app.command("reset")(reset_cmd)
app.command("readiness")(readiness_cmd)
app.command("diagnostic-card")(diagnostic_card_cmd)
app.add_typer(investigate_app, name="investigate")
app.add_typer(relations_app, name="relations")
app.add_typer(knowledge_app, name="knowledge")
app.add_typer(onboard_app, name="onboard")
app.add_typer(tags_app, name="tags")
app.add_typer(sensor_app, name="sensor")
app.add_typer(serial_app, name="serial")
app.add_typer(collect_app, name="collect")
app.add_typer(oee_app, name="oee")
app.add_typer(pdm_evaluation_app, name="pdm-evaluation")
app.add_typer(meter_app, name="meter")
app.add_typer(store_app, name="store")
app.add_typer(case_app, name="case")
app.add_typer(compliance_app, name="compliance")
app.add_typer(scan_app, name="scan")
app.add_typer(verify_app, name="verify")


@app.command("protocols")
def protocols_cmd() -> None:
    """Print the protocol/capability map (what iaiops supports)."""
    import json

    from rich.console import Console

    from iaiops.core.brain.overview import protocols_supported

    Console().print_json(json.dumps(protocols_supported(), default=str))


@app.command("mcp")
@no_audit
def mcp_cmd() -> None:
    """Start the MCP server (stdio transport).

    Requires a tool selection: set IAIOPS_MCP=<protocols and/or profile>
    (IAIOPS_MCP=menu prints the menu). IAIOPS_MCP_NO_BRAIN=1 strips the
    cross-protocol brain for multi-process sites with an iaiops-mcp-brain server.
    """
    import sys

    if sys.version_info < (3, 11):
        typer.echo(
            f"ERROR: iaiops requires Python >= 3.11 "
            f"(got {sys.version_info.major}.{sys.version_info.minor}).\n"
            f"Fix: uv python install 3.12 && "
            f"uv tool install --python 3.12 --force iaiops",
            err=True,
        )
        raise typer.Exit(2)

    from mcp_server.server import main as _mcp_main

    _mcp_main()


app.command("shift-brief")(shift_brief_cmd)


# Un-bypassable audit: govern every registered command (see iaiops.cli._govern).
# Runs once at import, after the app is fully assembled and before Typer builds
# its Click commands. A command cannot ship ungoverned by omission.
govern_app(app)


if __name__ == "__main__":
    app()
