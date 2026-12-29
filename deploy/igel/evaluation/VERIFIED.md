# IGEL handoff verification

## Current source evaluation — 2026-12-29

Source baseline: main `2fc8e18`; package metadata **iaiops 0.37.0**. This update
includes an English setup guide and a short-timeout configuration for the
synthetic joint demo. It does not publish a new package or certify an IGEL image.

The exact README venv/pip installation and default 90-second launcher were run
in fresh environments, with normal source installations (not editable installs):

| Environment | Python / pymodbus | Samples | Observed stopped | Unobserved |
|---|---|---:|---:|---:|
| macOS | 3.14.6 / 3.17.0 | 1,053 | 13.5 s | 20.1 s |
| Digest-pinned official Python Linux container | 3.12.13 / 3.17.0 | 1,032 | 13.6 s | 20.3 s |

Both default runs exit 0, record a collection gap, show fixture counters continuing
through the relay cutoff, observe recovery and import **zero** monitor events.
Counts/timings are observations, not acceptance thresholds or plant performance.
The [machine-readable receipt](../../../docs/evidence/igel-evaluation-2026-12-29/walkthrough.json)
records executed source hashes and installed Modbus transport provenance.

- A current-pip control exposed long retry delays with the normal ten-second
  endpoint timeout. The short 20-second test correctly refused OEE reporting for
  insufficient coverage (31 cases passed, eight fixture errors). Only the authored
  synthetic endpoint now declares `timeout_s: 0.5`; product defaults, the 50%
  coverage floor, semantics and gap refusal are unchanged.
- All **39** joint-demo/script/profile regressions then pass, including actual
  fixture sockets, network-write refusal, stop/gap/recovery, imported-event
  provenance, clock/identity checks, escaping, no-clobber output and isolation from
  inherited configuration. Separate locked QA dependencies run the tests; the
  actual demo subprocess uses the fresh pip environment with pymodbus 3.17.0.
- Repository Ruff check/format (865 Python files), Bash syntax and Bandit Medium+
  over product/MCP/joint-demo code pass. English-only Markdown and IGEL naming
  checks pass. Existing pymodbus fixture deprecations remain visible.
- The documented loopback HTTP server serves the HTML report, OEE detail, samples
  CSV and timeline CSV successfully and is then stopped.
- The published `0.37.0-factory` image manifest resolves; this is a metadata check,
  not an image-runtime or IGEL deployment pass.

The delivery branch name `delivery/igel-evaluation-033` is retained for the old
shared link and synchronized only after source review. Its historical name does
not identify the evaluated package version. Current source installs can include
unreleased main fixes and are not asserted byte-identical to the PyPI wheel.
Final full CI [52470592789](https://github.com/industrial-aiops/industrial-aiops/actions/runs/52470592789)
passed at #325 head `d321e1e`; source merged as `6928942`. The original shared
`delivery/igel-evaluation-033` branch was fast-forwarded to that main head. A
fresh clone using its documented branch name matches all executed source hashes
and installs package metadata 0.37.0; held scan Draft code is absent.
Historical results below keep their original versions and dates.

### Remaining joint-lab acceptance — NOT RUN

- [ ] Actual IGEL OS / UMS / IMH / IMC route, versions, networking and deployment.
- [ ] Two-host traffic visibility and actual timestamped monitor CSV export.
- [ ] Versioned AGNES API documentation, redacted event sample, authentication
  method and authoritative host/workload identity mapping; no credentials.
- [ ] Actual cross-host clock basis and authorized physical PLC/customer evidence.
- [ ] Independent-vendor PKI and any agreed OTLP/platform interoperability exercise.

A local application relay cutoff is not firewall packet loss or a monitor finding.
No IGEL/UMS account, AGNES API, proprietary SDK, customer data or physical PLC was
used. The shared Mermaid diagram remains a proposed lab topology in English.

## Historical records

### Handoff verification — 2026-11-13

Baseline: release commit `513951e`; package reports `iaiops 0.33.0`.
Changes in this handoff are documentation and a demo launcher only.

- Fresh isolated virtual environment: Python 3.13.12 on macOS, installed local
  source with the `modbus` extra using uv. Ubuntu/pip commands are provided but
  were not exercised on an Ubuntu guest in this handoff.
- Full `bash deploy/igel/evaluation/run-demo.sh`: exit 0; 867 stored samples
  across three tags; deliberate TCP server interruption; standalone HTML
  report generated. Counts/timings vary. Synthetic line, no physical PLC.
- `pytest -q tests/test_demo_script.py tests/test_profiles.py`: 29 passed.
- `ruff check .`: passed; `ruff format --check .`: 682 files formatted.
- `bandit -q -r iaiops mcp_server --severity-level medium`: exit 0, no Medium+
  findings (existing comment-parsing warnings).
- `bash -n deploy/igel/evaluation/run-demo.sh` and `git diff --check`: passed.

No full regression suite was rerun for these documentation/launcher changes.
No IGEL/UMS/IMH/IMC, external MCP client, traffic-monitor integration or
physical-device validation was performed. See README.md for the next exercise.

## Joint traffic demo source update — 2026-11-13

The handoff now also includes `demo/joint-traffic/`, and `run-demo.sh` launches
that exercise. These are source-only updates; the installed package and
published image remain 0.33.0.

- Default 90-second scenario / 93-second collection on macOS, Python 3.13.12,
  pymodbus 3.16.2: exit 0; **1,056 samples**, one connection-cut blind interval.
  Existing OEE engine reports **13.4s observed stopped**, **18.1s unobserved**,
  **80.51% observed-time coverage**. These are synthetic run results, not plant
  performance. Successful-attempt coverage is separately 92.47%; its denominator
  differs from time coverage.
- Fixture ticks continue incrementing during the relay cut. The local report
  imports **zero** external monitor events and makes no monitor-health claim.
- End-to-end socket tests cover valid stop observations, a blind window,
  continued fixture counters, recovery, rejection of public Modbus writes,
  cleanup of both listeners on cancellation, config isolation, evidence-source
  separation, CSV identity/timezone/schema validation, HTML escaping, and
  protection of existing output directories.
- `pytest -q tests/test_joint_traffic_demo.py tests/test_demo_script.py
  tests/test_profiles.py`: **39 passed**. Full product regression not rerun.
- `ruff check .`, `ruff format --check .`, shell syntax and whitespace checks
  passed. Bandit scan includes the new demo, with zero Medium+ findings.
- Generated report rendered in headless Chrome and visually inspected. Sample
  counts/timings vary; no OEE percentage is an acceptance threshold.

Only local software sockets have been exercised. The separate-host commands,
Linux/Ubuntu guest, IMH/IMC deployment, real monitor visibility/export, actual
cross-host clock alignment and physical PLCs remain **not yet verified**. The relay closes
application TCP connections; no firewall DROP or real packet-loss test was run.


## Fresh README walkthrough — 2026-11-13

- Exported source commit `16d05b4` to a new temporary directory (not a GitHub
  clone); created a fresh venv with `python3 -m venv .venv` and executed both
  documented pip install commands without uv. Python 3.13.12 on macOS; installed
  package reports `iaiops 0.33.0`.
- Ran the exact default `bash deploy/igel/evaluation/run-demo.sh`: exit 0;
  936 samples, 1 collection blind interval(s),
  13.5s observed stopped and 21.7s unobserved. HTML, CSV and JSON
  artifacts were generated. All data came from the synthetic software fixture.
- Ran the documented loopback HTTP report-server command and retrieved
  `/joint-report.html` successfully, then stopped the server.
- Checked English-only text, Bash snippet syntax and local relative links in
  the setup, joint-demo, previous OEE-demo and IGEL overlay Markdown documents.
- Docs now distinguish the supplied Project AGNES architecture from capabilities
  actually verified here. No AGNES capture/API/CSV exporter was tested.

The GitHub clone/pull path, Linux/Ubuntu/IGEL deployment and a real two-host
monitoring path were not exercised in this fresh walkthrough. Existing socket
and CSV-import test evidence above remains applicable; only documentation changed.

## Updated source baseline — 2026-11-16

The current handoff merges released 0.34.1 (`d7f98c8`) while retaining the branch
name for existing setup links. Earlier 0.33.0 measurements above remain historical.
The `opcua` and `all` extras now both require pyOpenSSL >=26.4; the built wheel
metadata was checked for both constraints. Local CA-chain/CRL checks are recorded
in `tests/test_opcua_pki_live.py` and the repository verification record. Those
checks do not establish independent-vendor PKI, hardware or IGEL compatibility.


Validation of the updated source on macOS / Python 3.13.12:

- `uv sync --extra opcua --extra modbus --extra telemetry` and wheel build passed.
- 66 applicable tests passed, including five actual encrypted PKI cases and the
  joint-demo/security/profile/packaging tests. Three upstream deprecation warnings.
- Default joint-demo launcher exited 0: 1071 samples,
  1 blind interval(s), 13.6s observed stopped and
  18.3s unobserved. Synthetic software data only.
- Ruff check/format, shell syntax and Bandit Medium+ gate passed.

Linux/IGEL, AGNES and independent-vendor CA/CRL verification remain untested by
this source update. Historical 0.33.0 results above were not relabelled.


## Main-branch review — 2026-11-16

PR #299 was reviewed and merged at `afc18b07b7448e9ee72bf02797c0981557967427`.
All six PR checks passed: Python 3.11 and 3.12 quality gates, dependency audit/SBOM,
Margo schema, container readiness and Linux integration contracts. Linux CI is
software/reference evidence, not IGEL guest, AGNES or physical-equipment testing.
The package version remains 0.34.1; additions stay Unreleased in CHANGELOG.
