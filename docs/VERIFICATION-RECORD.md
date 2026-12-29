# 验证记录 — what has actually been run, per protocol

## Stacked scan CLI source/installed-wheel refresh — 2026-12-28

#284 includes refreshed #281; 231 related scan/CLI/storage/evidence cases and
repository Ruff/format plus changed-source Bandit Medium+ pass. An independently
installed unpublished candidate wheel passes actual offline validate/export/repeat/
existing-output checks with matching contract source hash.
[Receipt and gates](SCAN-EVIDENCE-REVIEW-2026-12-28.md#stacked-cli-follow-on-284).
Neither Draft is merged or released; receiving importer/device/media acceptance stays open.


## Scan evidence current-main source refresh — 2026-12-28

[Review](SCAN-EVIDENCE-REVIEW-2026-12-28.md): #281 includes main `2fc8e18`; original
208 related cases pass. Four final loader controls fail on original and all
212 related cases pass after bounded regular-file/nesting handling. Whole-repo
Ruff/format and changed-production Bandit Medium+ pass. IA-06, physical device,
actual media and full PR CI are separate; keep Draft/release hold.


## Additional community runtime controls — 2026-12-28

[Four-direction results](community/2026-12-28-four-directions.md): native Fledge reduced CMake control reproduces serial fallback;
emulated full-source c_install reproduces failure and candidate success. Unchanged
Queue 50 passes in 253.798 seconds; no Queue source fix is justified. OPC current
net11 actual authorized HTTP/PostgreSQL final regression: original 99/1 vs fixed 100/0.
SEAPATH 835 native unit tests /99.84% coverage and six actual timer/exporter cases
pass using synthetic LVM commands. Galaxy 503 leaves full prepare/deployment NOT RUN.
These are bounded source/service checks, not physical or released-version acceptance.

## Sparkplug lifecycle fix — 2026-12-28

[Original/fixed receipts](community/2026-12-28-sparkplug-lifecycle.md): released
0.37.0 fails five broker-restart checks; the unpublished candidate wheel passes
all 11 lifecycle checks and 121 relevant offline cases. Actual broker Last Will,
reconnect SUBACK and alias invalidation are covered; no equipment, TCK or new
package publication is implied. Final full CI52319586733 passed; #323 merged main `3120ca5`.

## PR #295 installed-wheel live acceptance — 2026-12-28

[Receipts](community/2026-12-28-pr295-live.md): independently installed iaiops
0.37.0, pinned Tahu and real loopback broker pass 11 checks/nine acknowledged and
tap-processed frames. Checksum-verified eKuiper 2.4.2 passes readiness-probe,
quality/window count three/sum 60, silence and API cleanup checks. 102 related
local regressions plus changed Python Ruff/format/Bandit pass. Final head `553874c`
passed CI 52192896300 and source review; merged as `d8192a3`. No reconnect/actual Last Will, event-time, TLS, TCK or physical claim.

## Fledge cleanup regression — 2026-12-28

[cleanup fix and receipts](community/2026-12-28-fledge-cleanup.md): original stock-plugin service abort reproduced; two original manager-method regressions fail, candidate 112 native cases and 50 focused repeats pass.
Actual service passes 40 official-plugin and 10 capture-plugin cleanup cycles, plus ten rule-update/direct-delete cycles and
a recreated-name trigger/clear callback pair with unchanged worker PID. Upstream
notification-service #111 remains open with DCO SUCCESS and REVIEW_REQUIRED,
without new feedback. Own receipt/ledger #321 passed final CI 52192782535 and
merged as `a38ac01`; that is not an upstream merge. Repeated whole-suite diagnostic,
physical equipment and release compatibility matrix are not passing claims.

## Community current-target and actual-service checks — 2026-12-27

[Margo results](community/2026-12-27-margo-rerun.md): #92 `e6e1d40`, #93 `f33fae7`,
Sandbox #545 `59db798` now incorporate current targets. Original controls reproduce
the intended failures; candidate local race/vet/offline checks and the three
contributor-fork Linux jobs pass. No upstream merge or actual WFM/device pass.

[Fledge runtime receipt](community/2026-12-27-fledge-live.md): real source-built core,
storage, notification, HTTP south and loaded capture plugin processed synthetic
loopback data. Four single-item and four declared average-window callbacks matched.
Default suppression/reordering failures and a config-delete SIGABRT remain retained;
lifecycle/version controls and physical/customer validation are not complete.
The Python 3.10 feeder fix and real wire-receipt regression pass with 78 relevant
local tests, repository Ruff/format and changed-helper Bandit Medium+. Full PR CI
and source integration are tracked on the owning PR, separate from these receipts.

## PH-1 synthetic laboratory contract — 2026-12-27

147 combined local regressions passed across the new contract, existing lab demo,
base evidence bundle and shift brief. Repository Ruff lint/format and Bandit
Medium+ over iaiops, mcp_server and the lab demo passed. A newly exported bundle
retained eight attempts (COMPLETE=3, GAPS=2, REVIEW_REQUIRED=2, INDETERMINATE=1),
verified its isolated one-row audit chain and replayed successfully. The original
PH-0 bundle and receipt remain historical and require the original evaluator.
[PH-1 receipt and source hashes](evidence/lab-evidence/ph1-contract-2026-12-27.json).
A local candidate wheel built and reproduced the golden result through an isolated
import; it excludes demo files and was not published. Remote CI/integration are
tracked separately on [PR #310](https://github.com/industrial-aiops/industrial-aiops/pull/310); package remains
0.37.0, with no new publication. Vendor parsing, real records/instruments,
scientific method/QC and customer benefit are **NOT RUN**.

## Synthetic laboratory evidence demo — 2026-12-27

Source review for [PR #309](https://github.com/industrial-aiops/industrial-aiops/pull/309)
reran 59 combined regressions, repository Ruff, changed-code format and Bandit
Medium+ checks, then independently replayed all eight saved attempts. The original
implementation commit e94c02ed passed [all six CI jobs](https://github.com/industrial-aiops/industrial-aiops/actions/runs/52068995417).
Review documentation adds no runtime behavior; source integration and actual
customer acceptance remain separate.

Source-only operator demo, no new MCP/protocol or release. Eight synthetic attempts
retain negative labels, gaps, context overlap and retries; review/training/release
remain ungranted. Actual isolated audit chain and offline ZIP replay pass.
59 combined local regressions (lab demo/base evidence/shift) and changed-code
Ruff/format/Bandit Medium+ pass. [Receipt](evidence/lab-evidence/synthetic-2026-12-27.json).
Real instruments, vendor parsers, LIMS/CDS, method/QC reviewer and customer benefit
are **NOT RUN**, tracked in [the dedicated worklist](LAB-EVIDENCE-WORKLIST.md).

## CI efficiency first increment — 2026-12-27

91 focused local regressions passed using base + development dependencies only:
complete-PR routing, fallback/required-check failure handling, JUnit reporting and
existing README/version/claim/brand contracts. Repository Ruff lint/format,
actionlint (including shell checks) and Bandit Medium+ across product code and the
new CI helpers passed. Newly added local documentation links were checked offline.
[Scope and retained-evidence policy](CI-MAINTENANCE.md). Remote prose verification passed 91 cases in an 84-second workflow; an intentional
broken-link probe failed both existing required gate names and the aggregate
result. The temporary draft #311 was closed without merging.
[Rollout receipt and measured boundaries](evidence/ci/2026-12-27/rollout.json).
Full source CI is tracked separately on the implementation PR; scheduled/bot activation
requires default-branch integration. Product version remains 0.37.0, unreleased
CI tooling only; no runtime or device validation is claimed.

## Margo PR4 evaluation preparation — application supplier

Source review for [PR #308](https://github.com/industrial-aiops/industrial-aiops/pull/308)
reproduced the recorded delivery SHA-256 and both OCI manifest digests from a new
output directory. All six repository CI jobs passed for `ca6b139`
([run](https://github.com/industrial-aiops/industrial-aiops/actions/runs/50715755935)).
The preparation results and external acceptance limits below remain distinct.

Separate `0.37.0-pr4.1` candidate: pinned PR4 core/Compose sources, schema controls,
23 focused/package regressions and static checks passed. ORAS 1.2.0 reads/pulls both
prepared OCI layouts. Official immutable 0.37.0 runtime signature verified with
the committed public key and default cosign checks. Docker 27.5.1 Linux/aarch64
ran the no-network synthetic CLI fixture, refused premature confirmation and
preserved receipts/ZIP hashes across restart; temporary container/volume removed.
No new artifact publication/signature, Margo WFM/Target pairing, MIAF, Collector
or live-device acceptance. [Receipts and limits](evidence/margo/pr4-evaluation/README.md).

## 2026-12-13 — frozen process simulation and deterministic brief

226 local regressions passed across drift/evaluation/brief, existing PdM/baseline,
CLI/MCP governance, audit origins, alarm/loop/quality and brand isolation. Ruff
lint/format and Bandit Medium+ passed on changed code. HTML rendering received
an additional focused check after presentation refinement.

Official TEP V1 files matched official MD5, with actual SHA-256 recorded. Native
RData conversion and frozen xmeas_9/run1 normal/IDV13 evaluation completed; bundle
inventory/source/recomputed results replayed. First post-injection signal was
**9h27m late**, not predictive lead. Four of 192 assessments abstained; zero false
alert episodes in 54.05 scored normal hours. Single-channel/run scope only.
TEP brief has drift/quality evidence; alarm and loop mapping remain missing.
Detailed replay subsequently completed on a 2-vCPU/32-GB Linux VM at original
commit 8f2ec47: all 226 regressions and static gates passed. Native normalized
input and metrics match the Mac, bundle replay and HTML determinism passed,
and six audit-chain rows verified. Conversion RSS ~7.8 GiB, elapsed 19.37s.
Raw data/environment now remain on the VM, outside Git; 867 MiB of duplicate
Mac raw data was removed after SHA-256 and native-replay verification. Private
workspace testdata keeps the location registry and small result cache.
[Evidence and limits](evidence/process/tep-2026-12-13/README.md).
No CI, release, plant/device verification or protocol-level change.

## 2026-12-13 — slow-drift local synthetic regression

P-A1 local candidate, unreleased: 62 focused tests passed (drift, prior baseline,
contextual baseline and server governance). Shared CLI/MCP engine equivalence and
CLI failed-audit refusal passed. Changed-code Ruff/format and Bandit Medium+ pass.
No plant/TEP data, device or live Collector was tested; no protocol level changes.
[Scope and evidence](PROCESS-DRIFT.md). Full CI and public simulation evaluation
remain pending, separate from this deterministic synthetic check.

## Merge review — 2026-12-07

The operator requested review and merge to main. The local isolated review-gate
suite passed: **39 tests**, with `PYTHONPATH=src` and the existing iaiops Python
environment. Ruff lint/format and Bandit Medium+ checks passed for the community
scripts. PR CI is required before merge. These checks do not build/load the Fledge
plugin, run upstream patches or contact the Margo/SEAPATH lab; those acceptance
items and external submissions remain pending in the weekend queue.

## 2026-11-22 — WFM PR #93 with unchanged released applications

Candidate WFM commit `316457f` fixes same-name application/version onboarding
and rejects incomplete packages before deployment writes. Original-source tests
reproduced both the collision and nil-description panic; Linux package tests,
25 race repetitions and vet passed. Focused fork CI passed; upstream PR CI awaits
administrator approval (HTTP 403 for this account). Legacy commented workflows
also have configuration failures; all-upstream-green is not claimed.

In real Sandbox, PENDING/FAILED requests returned 409 with no deployment, version
change or WFM restart. Unchanged signed 0.35.0/0.36.0 packages were simultaneously
ONBOARDED; 0.36.0 deployed INSTALLED/healthy with signed runtime image identity
and 14 official-wheel module hashes. Full synthetic PdM/feedback/refusal/audit
workflow, six ZIP inventories and MCP 401/200 passed. No source overlay or app rebuild.
Normal manifest **15 → 16 → 17**, then zero deployments/test containers/volumes;
test package records/secrets removed, original WFM container/image and agent
configuration restored. The fix remains an unmerged upstream candidate. Collector
reception is NOT RUN; the separate same-package acceptance is in ROADMAP.md.
[Evidence, build/trust setup, CI limits and cleanup](evidence/margo/wfm-package-identity-readiness-2026-11-22/README.md).

## 2026-11-22 — released 0.36.0, PdM complete workflow in Sandbox

Tag `v0.36.0` / `20c52bb` published successfully to PyPI, five signed image
editions, signed Margo OCI/tar and MCP Registry; release CI passed all six jobs.
Real reference WFM deployed the unchanged signed package and reported INSTALLED;
healthy non-root/read-only workload image matched the signed index. No source
overlay: installed 0.36.0 and 14 module hashes matched the official PyPI wheel.
Five synthetic windows and all four feedback states passed, including existing
case confirm/dismiss, matching audits and maintenance bridge with no learning.
Premature confirmation/dismissal, contradictory maintenance and policy rebinding
were refused. All six exported ZIP inventories reverified; MCP 401/200 passed.
The reviewer was scripted synthetic annotation, not physical/human validation.

An initial stale pip index required failed-job rerun. A failed WFM catalog import
(display-name collision) and nil-description panic required deleting that failed
record and reimporting after WFM auto-restart; the unchanged package then onboarded.
Those WFM defects remain unresolved; no application source workaround was used.
Normal manifest progression **13 → 14 → 15** preserved anti-rollback. Final WFM
zero deployments, device zero test containers/volumes, agent running without test
secrets; temporary cache alias and transport archives removed.
[Formal results, artifacts, incidents and limits](evidence/pdm/released-0.36.0-sandbox-2026-11-22/README.md).

## 2026-11-22 — P0 PdM evaluation/feedback (local candidate, unreleased)

Source `a84e233`, based on main `1a9ad5d`, adds frozen-threshold offline evaluation
and diagnosis-bound feedback, reusing `pdm_forecast`, `case confirm/dismiss` and
maintenance-log normalization (`learn=False`). Five synthetic windows deliberately
include TP/FP/TN/FN and abstention. Pending → premature-confirmation refusal →
existing confirmation CLI → linked maintenance export passed, using an explicitly
scripted synthetic reviewer; no real engineer/plant confirmation is claimed.

Non-integration regression: **4780 passed, 2 skipped, 250 deselected**. After
synchronizing local editable-install metadata to declared version 0.35.0, the final
scenario and **219 focused/compatibility/version checks** passed. Ruff check/format
(705 files) and Bandit Medium+ passed. Exported hashes and selected engine-module
hashes match the candidate commit. No training, threshold update, physical PdM,
public-dataset performance or Sandbox validation. This is not in the published
0.35.0 wheel. [Dated evidence and review](evidence/pdm/p0-evaluation-feedback-2026-11-22/README.md).


## 2026-11-22 — released 0.35.0, package-only Sandbox verification

Published tag `v0.35.0` / `dc5403f`: PyPI, five signed multi-arch image editions,
Margo OCI package/component and signed tar mirror, locked SBOM and MCP Registry.
All release CI/publication jobs passed. Downloaded wheel/sdist/SBOM hashes and
image/package/component signatures were verified before deployment.

The unmodified OCI package was mirrored into Harbor with equal manifest digest.
Real WFM deployment `be1357a5-a662-4569-9df6-778d920fd407` reached INSTALLED;
its non-root/read-only-rootfs container was healthy and used the verified official
factory image. **No source overlay:** installed metadata 0.35.0, site-packages
paths, no PYTHONPATH, and five runtime module hashes identical to the official
PyPI wheel. Sufficient synthetic replay measured one 6-second stop, root cause
null; missing samples and stale current-mode input withheld the observation.
All exported hashes verified; replay never claimed current plant readiness.
Twenty live Mosquitto single-publication sessions plus silence expiry passed;
MCP authentication returned 401/200. No physical OT gateway/plant or second vendor.

Normal cleanup advanced manifest 11 → 12 → 13 without lowering the rollback
floor. WFM/device caches/test containers/volumes are empty; the agent is running
without test secrets. [Released-package evidence, ZIPs and limits](evidence/margo/released-0.35.0-sandbox-2026-11-22/README.md).


## 2026-11-22 — diagnostic readiness reference (candidate, unreleased)

Candidate source `c04b732df6abc6195edd6556a18280ad8e14572e`, package metadata
0.34.1, on `feat/sandbox-diagnostic-readiness`; local baseline and origin/main
were `f76ebb9`. This is not a published 0.34.1 artifact verification. The real
Sandbox trial used the released **0.34.0** package/component/base image plus an
explicit source overlay for CLI processes. WFM reported INSTALLED; the non-root,
read-only-rootfs application was healthy. Sufficient synthetic run-state data
produced one 6-second stop (physical cause null); missing critical samples and
current-mode stale evidence both withheld the result. Replay never claimed live
readiness. All exported inventory hashes verified. MCP auth boundary: 401 without
a token, 200 initialize with the valid test token. No OT hardware/external model.

Broader non-integration regression: **4743 passed, 2 skipped, 250 deselected**.
The final guard/test additions were rerun separately: latest candidate focused,
CLI governance and brand checks **51 passed**;
repository Ruff check/format passed (697 files); Bandit Medium+ scan exit 0.
The [dated evidence record](evidence/margo/readiness-sandbox-2026-11-22/README.md)
contains the actual ZIP/HTML cards, audit references, input pins, timing and
limitations, as well as the broader regression and cleanup outcomes.

## 2026-11-21 — Sparkplug historical replay (local fix, not released)

Baseline: local `main` ae443b7, package version 0.34.1; the correction is on
`fix/sparkplug-historical-cache`, integrated into local main only; not pushed or
published. This is an offline,
synthetic protobuf cache regression, not an external gateway, broker/TCK or OEE test.

`tests/test_sparkplug_historical_cache.py` failed in six cases before the fix
(one existing-safe ordering passed). After the fix its seven cases pass, along
with `test_uns_tap.py`, `test_sparkplug.py`, `test_sparkplug_parent_death.py` and
`test_sparkplug_recorded_frames.py`: **76 passed**. Names and BIRTH-learned aliases
are covered for node/device DATA. Historical values preserve the live value and
timestamp, do not postpone expiry or revive an expired reading, and do not
create a live reading when no live value exists. A subsequent live publish still
updates the cache. Mixed history/live payloads work in both orders.

Integration checks for this local change: `pytest -q -rs -m 'not integration'`
completed with **4718 passed, 2 skipped, 250 deselected**. Skips: PROFINET's
pnio-dcp does not support macOS; the missing-pyarrow error case is inapplicable
because pyarrow is installed. The unfiltered run was interrupted while its Docker
discovery test waited for dependency installation (1055 passed, 6 skipped before
interruption); it is not a full-suite pass. Its test container was stopped.
Full-repository `ruff check .`, `ruff format --check .` (692 files), and
`bandit -q -r iaiops mcp_server --severity-level medium` passed. This includes
the non-integration governance, brand-isolation and model-free-layer checks.

Protocol basis: Sparkplug 3.0.0, `is_historical` field description (PDF page 75):
[specification](https://sparkplug.eclipse.org/specification/version/3.0/documents/sparkplug-specification-3.0.0.pdf#page=75).
This tap has no history sink: historical metrics remain decodable, but are
excluded from its live-read cache. No gateway or downstream OEE correctness is claimed.

> **This file records evidence, not intent.** Every row says what was executed, by
> which test, at which rung of the ladder in
> [`PREVIEW-VERIFICATION.md`](PREVIEW-VERIFICATION.md) — and what was **not**.
> If a claim here cannot be reproduced by running the named test, the claim is wrong
> and should be deleted rather than softened.
>
> Last updated **2026-08-02** (third pass: four independent reviews of the day's
> work found three more product defects — an RCA pre-incident window diluted to
> its oldest samples on any historian with many tags, an IoTDB header whose
> unrecognised column names failed silently, and a malformed `endpoint_url` that
> still leaked a thread — plus a CI gate that checked container banners instead
> of the ports the tests actually connect to, and two rung labels that claimed
> more than they had. All fixed; see the 0.21.1 CHANGELOG entry.)
>
> Previously updated **2026-08-02** (second pass the same day: the two historian TSDBs
> went from rung 1 to 2a, which cost two product fixes — see note ⁶ —
> **PROFINET-DCP went from mock-only to 2b** on a veth pair, which cost a
> documentation fix — see note ⁷ — **EtherNet/IP's PCCC and Micro800 routes joined
> its Logix route at 2b**, **the MCP network transports and MTConnect `/assets`
> joined the live set**, **OPC-UA met a third-party stack for the first time** and
> cost two thread-leak fixes plus a documented interop wall — see note ⁸ — and the
> NATS live tests now have a broker on every CI build instead of skipping). The
> follow-up register at the bottom is the durable list of what is still worth
> testing, what is not, and the open questions — it is there rather than in a chat
> log so it survives the session that produced it.
>
> Previously updated 2026-08-01, after a code review of the day's changes found a
> harness bug that made this file's S7 row overstate (WORD reads returned silently
> wrong data), a test whose docstring described a wire path that never runs, and a
> protocol classified one rung too high. All three are corrected below and the
> corrections are visible rather than quietly folded in.

## The rungs, in one line each

| rung | meaning | who judges our frames |
|---|---|---|
| **1** | codec / API surface against the real library | the library's own symbols |
| **2a** | real wire to a **third-party** server | somebody else's implementation of the spec |
| **2b** | real wire to a server **we wrote** from the spec | the third-party *client* parses our frames |
| **2c** | real wire, but **both ends are ours** | nobody independent |
| **3** | real physical / vendor-virtual device | the device |

**2b ≠ 2a, 2c ≠ 2b, and no amount of any of them adds up to 3.** Rung 3 is **zero
for every protocol in both repos.** Nothing below changes that.

## Source-only joint traffic demo (2026-11-13)

On `delivery/igel-evaluation-033`, `demo/joint-traffic/` exercises a loopback
pymodbus server through a read-only application TCP relay and existing governed
CLI collection. A 90-second synthetic scenario / 93-second collection stored
1,056 samples, observed 13.4s stopped and 18.1s blind, and generated a common
source-labelled timeline. The fixture continues incrementing while collection
connections are cut. No monitor findings are fabricated or imported by default.

This does not raise any protocol's hardware-verification rung. Separate-host
network visibility, Ubuntu/IGEL runtime, actual monitor exports and cross-host
clock alignment remain **待核实**. The cut is not a packet-loss test. Detailed
commands and test scope: [`../deploy/igel/evaluation/VERIFIED.md`](../deploy/igel/evaluation/VERIFIED.md).

## Local OPC UA CA-chain/CRL fixture (2026-11-16)

`tests/test_opcua_pki_live.py` drives the actual connector against an encrypted,
strict local asyncua server with ephemeral root/intermediate/client certificates.
Checks: valid chain accepted; missing issuer, revoked leaf, expired leaf and wrong
ApplicationUri rejected. Root and intermediate are explicitly loaded into the
fixture trust store; no root-only transmitted-chain discovery is claimed.

This is same-stack software evidence, not a physical or independent .NET server
PKI pass. Fixtures use correctly signed, current CRLs. asyncua's TrustStore loads
revocation serials; these tests do not establish CRL signature/issuer/freshness
validation. Vendor PKI, client-side chain validation and GDS remain pending.

## External Tahu offline lifecycle probe (2026-11-16; merged via #300)

Tahu develop `c19db8c926dcc8c1f28ad604a13d73d95f281323` Python helpers generated
NBIRTH/DBIRTH/NDEATH payloads. Offline replay reproduced a child device reading
remaining accessible after its parent's NDEATH on main `1508515`. Parent-death
refusal and its regression landed on main in PR #300, still unreleased; an unrelated node remains readable and
recovery requires the corresponding BIRTH messages. Reproduction/provenance:
[`community/2026-11-16-entry-points.md`](community/2026-11-16-entry-points.md).

72 relevant tests plus 14 boundary tests passed. This is independent-payload
codec/cache evidence, not broker, device or TCK validation; no protocol rung is
raised and no upstream defect is attributed to Tahu. Timestamp default behavior
is already covered by upstream PRs #398/#472. No report was sent upstream.

## Fledge notification function probe (2026-11-17)

Pinned notification-service `e0e8437` reason enrichment was compiled locally with
only a no-op logging sink. Five cases preserved supplied evaluation data and
existing reason fields. Source caller inspection found enrichment before delivery
queueing; the queue/plugin path itself was not executed. Full Fledge, release
bundle, Docker and threshold/delivery integration remain untested. Report and raw
result: [local probe](community/2026-11-17-fledge-notification.md).

## Base package (`iaiops`)

| Protocol | Rung | Test | What actually runs | Not covered |
|---|---|---|---|---|
| **OPC-UA** | **2a**⁸ | `test_opcua_discovery.py`, `test_opcua_server.py`, `test_opcua_alarm_events.py`, `test_opcua_security.py`, `test_opcua_thirdparty_live.py`, `test_opcua_cert_trust_live.py` + `scripts/opcua_cert_harness.sh` | Real `asyncua` server: browse/discovery, tag model, alarm events, security-policy surface. Against **Microsoft opc-plc** (OPC Foundation .NET stack — an independent implementation): endpoint discovery, a real session, browse of the SERVER's own address space, typed reads with its status codes and timestamps, and its own `BadNodeIdUnknown`. **Certificate trust enforced both ways** on a second, strict server: an unknown client certificate is refused (and filed under `pki/rejected`), promoting it opens the encrypted Basic256Sha256 session, and a certificate whose SAN URI does not match the client's ApplicationUri stays refused even once trusted | A real vendor server (Siemens/Kepware/…) and its address-space quirks; a real PKI with a CA and CRLs; GDS / push provisioning |
| **Modbus TCP** | 2a | `test_modbus_tcp_live.py` | Real `pymodbus` `ModbusTcpServer` over loopback: FC03/FC04/FC01/FC02, float32 decode, non-zero start address, `apply_template` picking the declared register file (both banks exercised), `health_summary`'s per-address session, out-of-range → teaching error | Physical Modbus-TCP device; RTU-over-TCP gateways |
| **Modbus RTU** | 2a | `test_modbus_rtu_live.py` | Real `pymodbus` `ModbusSerialServer` over a socat PTY pair — actual RTU/CRC framing, all four function codes, float32 | Physical RS-485 bus / USB adapter; multi-drop addressing; baud/parity mismatch behaviour |
| **MQTT / Sparkplug B** | 2a | `test_uns_live_integration.py`, `test_mqtt_retained_undo.py`, `test_uns_tap_live.py` | Real **mosquitto** broker through the full paho loop: UNS audit, Sparkplug schema from NBIRTH, retained-publish BEFORE capture and inverse round-trip. **The collection tap** against a broker on another host, with an edge node publishing to the spec — alias-only NDATA, periodic re-BIRTH, epoch-millisecond metric timestamps: staleness, NDEATH and never-published all become gaps rather than readings, and re-reads of the last-value cache are counted apart from publishes (2026-09-16; six defects found this way, every one invisible to the mocked suite) | Production EoN node / Sparkplug host application — **the edge node is ours, written to the spec, not a commercial one** (待核实); broker auth/TLS; a broker product other than mosquitto |
| **BACnet/IP** | 2a | `test_bacnet_live.py` + `scripts/bacnet_live_harness.sh` | Real `bacpypes3` virtual device, **two IPs on one subnet**, real UDP broadcast Who-Is/I-Am round-trip; **the write path** — dry-run verified by reading back, BEFORE capture checked against what the device held, and the read-back `after`/`verified` reporting | Physical HVAC/BMS controller; COV subscription; trend logs; **whether a real controller accepts the write** — this virtual device does not, which is how the unverified `applied: true` was found (note ⁵) |
| **MTConnect** | **2a**¹⁰ | `test_mtconnect_agent_live.py` (2a, `scripts/mtconnect_agent_harness.sh`) · `test_mtconnect_live.py` (2b) | **2a**: the MTConnect Institute's `cppagent` (`mtconnect/agent:2.7.0.13`) serving a two-machine model — its own `Agent` device stream, `AVAILABLE` while the machines are `UNAVAILABLE`, `/probe` device model, `/current` attribution. **2b**: URL from host/port, `/sample?from=&count=` query, streamed body, **DTD/XXE guard on the first chunk** (discriminated from the full-body guard), size cap while reading, long-poll cursor advance + `instance_changed` stop, **`/assets` fetched and parsed** | Real machine-tool agent (Mazak/Okuma/…) with a **connected adapter** — the reference agent runs with none, so every value is `UNAVAILABLE` and no live SAMPLE has been decoded |
| **SECS/GEM** | 2a⁴ | `test_secsgem_live.py` + `secsgem_equipment_harness.py` | Real `GemEquipmentHandler` in HSMS PASSIVE, our real `GemHostHandler` ACTIVE: S1F1/F2, S1F11/F12, S1F3/F4, S2F29/F30, S2F13/F14, S5F5/F6, and an **unsupported S7F19 teaching instead of returning raw bytes** | Real fab equipment; S7 process-program transfer; collection events / alarms in motion; **repeated short-lived sessions** (see note ²) |
| **Mitsubishi MC** | **2b** | `test_mc_live.py` + `mc_plc_harness.py` | Real `pymcprotocol` `Type3E` client vs **our** SLMP-3E server: CPU identity, batch word/bit read, signed-word decode, offsets, random read of words+dwords, write BEFORE capture verified by read-back | Physical MELSEC CPU; 1E/4E frames; ASCII mode; iQ-R addressing |
| **S7comm** | **2b** | `test_s7_live.py` + `s7_plc_harness.py` | Real `pyS7` client vs **our** ISO-TSAP server: COTP connect, PDU negotiation, DB/merker reads, signed INT, big-endian REAL, **WORD/DWORD/DINT/LREAL widths**, offsets, write BEFORE capture verified by read-back | Physical S7 CPU; PUT/GET access control; optimized-DB blocks; STRING/WSTRING; **our own bit handling** (see note ³) |
| **EtherNet/IP** | **2b** (tag layer) · **2a**¹¹ (identification) | `test_eip_live.py`, `test_eip_pccc_live.py` + `eip_plc_harness.py` + `eip_pccc_plc.py` · `test_discovery_eip_live.py` (2a, `scripts/enip_simulator_harness.sh`) | Real `pycomm3` vs **our** CIP PLC, on all three driver routes. **Logix** (`LogixDriver`): RegisterSession, ListIdentity, Forward Open, connected messaging, tag-list upload, single + Multiple-Service-Packet reads, write BEFORE capture verified by read-back. **PCCC/`slc`** (`SLCDriver`, CIP service 0x4B carrying DF1): processor-type diagnostic, the File-0 directory sequence behind `eip_list_tags` (including its POSITIONAL file numbering), typed reads of N/F/B/T elements, **ST string files** with their swapped words, a masked bit write that leaves its neighbour alone — on a wide element as well as a 2-byte one — and **a device-side refusal of a bad address**. **Program-scoped tags** are listed, read and written on the Logix route. **Micro800**: pycomm3's own catalog-number detection, asserted by the batching that does NOT happen on the wire | Physical ControlLogix/CompactLogix/SLC-5-05/MicroLogix/Micro8xx; UDT/structured tags; program-scoped tags; PLC-5 addressing; ST/A files; a PCCC route bridged through a ControlLogix backplane |
| **Omron FINS** | **2c** | `test_fins.py` | Real UDP/TCP sockets — but the client is **in-repo** (stdlib) *and* the server is ours, so no independent implementation is involved | Physical Omron CPU; everything about the wire format is our reading of it |
| **HART-IP** | 1 + **2c** | `test_hart.py` | Command codec against the third-party `hart_protocol` (rung 1); the HART-IP UDP/TCP **transport is in-tree** and exercised against our own socket server (rung 2c) | Physical HART-IP gateway / multiplexer; burst mode against real devices |
| **IO-Link** | **2c** | `test_iolink.py` | Real HTTP against our mock master — **the vendor JSON API shape is our assumption** | Any real IO-Link master (ifm/Balluff/…); JSON schema drift |
| **serial ASCII** | **2c** | `test_serial_link.py`, `test_serial_integration.py` | A pty pair through the real `pyserial` path and a local TCP device-server path; on the lab LAN, raw TCP to **our own** weighing simulator — the line formats are our profiles' reading of the instruments | Any real instrument (scale, gas analyser, barcode reader); no serial profile ships — the line format, terminator, encoding and status codes of any profile a site writes stay `待核实` |
| **PROFINET-DCP** | **2b**⁷ | `test_profinet_live.py` + `profinet_dcp_station.py` + `scripts/profinet_dcp_harness.sh` | Real `pnio-dcp` over a **veth pair** — raw layer-2 frames, ether-type 0x8892: IdentifyAll discovery (MAC read off the reply's Ethernet header), identify-by-name hit and miss, a **unicast DCP Get** (proven by what the station received, not by the answer), the governed **DCP Set** applied and reversed via the captured BEFORE, and the dry run proven to put no Set on the wire | A real ERTEC/Siemens station; RT cyclic data (out of scope); Blink / factory reset (out of scope); a real segment's timing and vendor quirks |
| **EtherCAT** | mock only | `test_ethercat.py` | Nothing on a wire | **Everything.** Structurally untestable without hardware — no software simulator exists |
| **BAS (Metasys/Niagara)** | mock only | `test_bas_tools.py` | Vendor REST mocked | Real supervisory controller; vendor API drift |
| **Ignition gateway** | mock only | `test_ignition_tools.py` | Vendor REST mocked | Real Ignition gateway; API version drift |

¹⁰ **MTConnect reached 2a by running the reference agent, and it cost two product
fixes.** Everything in the MTConnect suite talked to a server this repo wrote —
which proves the parser reads what we emit and nothing about what the MTConnect
Institute's `cppagent` emits. Running `mtconnect/agent:2.7.0.13` on an empty
configuration showed two things our fixtures could not:

* the agent streams its **own `Agent` device** beside the machines, and its
  `Availability` is `AVAILABLE` whenever it is answering. `mtconnect_oee_snapshot`
  picked data items by TYPE across the whole document and kept the last, so a
  stopped machine could be reported as available — the direction that INFLATES
  availability. Now scoped to one device, with an optional `device:` on the
  endpoint and a refusal when an agent serves more than one.
* a machine whose adapter is not connected is `UNAVAILABLE` — MTConnect's own
  word for "the agent has no valid value" — and that was rendered as `down`.
  Blindness reported as downtime, the substitution #202 removed from RCA.

Neither is exotic: one agent in front of several machines is the ordinary
deployment, and the `Agent` device appears on a default install. Both were
invisible for as long as the only server was ours.

**What 2a here does NOT cover:** the reference agent runs with no adapter, so
every machine value is `UNAVAILABLE` and no live SAMPLE observation has been
decoded end to end. A real machine tool remains rung 3, unchanged.

¹¹ **EtherNet/IP identification reached 2a against `cpppo`, and the survey was
doing something other than what it said.** The discovery probe is named
`eip_list_identity`, its rationale reads "CIP identity object read over explicit
messaging", and it called `eip_controller_info` — which opens a
`pycomm3.LogixDriver`. `LogixDriver.open()` runs `_initialize_driver`, which ends
in `get_tag_list(program="*")`: **the controller's entire symbol table, every
program-scoped tag included**. The default `inventory` profile's preview says
"one minimal in-spec read per candidate", "never walks an address space", and
"authorization: not required", and the signed wire summary recorded the whole
thing as `eip_list_identity: 1`. For a product whose claim is that the artifact
you sign is what happened, this was the worst place to be wrong.

Measured against the simulator, the probe went from **6 requests / 324 bytes to
3 / 76** (RegisterSession, ListIdentity, close). Against a real ControlLogix the
old path would have continued into the symbol upload, so the true difference is
larger than that.

The same call also failed on anything that is not a Logix controller. A device
answering ListIdentity as a drive or an I/O adapter — most of the EtherNet/IP
installed base by device count — came back as an open port with no vendor, which
reads as "we found nothing here".

**What 2a here does NOT cover:** cpppo implements the Identity object and a tag
interface but none of the Logix objects `LogixDriver` needs — 0x64 returns a
reply pycomm3 cannot parse, 0x6B and 0x6C drop the connection. The Logix TAG
layer stays at 2b against our own `eip_plc_harness.py`, and a physical
ControlLogix stays rung 3. Recorded so the next person does not re-evaluate
cpppo for that purpose.

¹ **Corrected from 2a after review.** The first version of this file argued that
because the transport is HTTP + stdlib XML rather than a bespoke binary frame, the
"wrong together" risk did not apply. That argument does not hold: the *content* —
the Streams/Devices documents and the `nextSequence` / `instanceId` header
semantics — is hand-written by the same person who wrote the expectations, which is
exactly the 2b condition. The transport being third-party rescues the framing, not
the protocol semantics.

² **Repeated short-lived HSMS sessions are not proven.** `GemEquipmentHandler` does
not reliably return to `NOT_COMMUNICATING` between connects, so the test gives each
case its own equipment process. Whether real fab equipment behaves the same is
`待核实` — HSMS's T7 timer exists for that reason, so it is plausible; it is equally
plausible this is specific to secsgem. **Nothing is asserted either way.**

⁴ **SECS/GEM's 2a is real but narrower than it looks.** Host and equipment both come
from `secsgem`, so a misreading *inside that library* would satisfy both ends. The
rung holds for our connector code — an independent implementation of the GEM state
machine judges it — but not for the SECS-II codec layer beneath.

⁵ **BACnet's two-IP harness also runs off CI, which was previously written off.**
A privileged Linux container is enough — it adds the second address to its own
`eth0`, so no host networking is involved and no second machine is needed
(verified 2026-08-02 on macOS/arm64, where the earlier attempt against the host's
network had failed and been blamed on "the VM's bridge"). The same shape works
for PROFINET's veth pair and for the TDengine and energy protocol stacks, which
means every non-hardware row in this file can be reproduced on a developer
machine, not only on a runner.

**The BACnet write's `applied: true` was an unverified claim, found by this test.**
BAC0's `write()` returns `None` and raises nothing whether the device honoured the
request or silently dropped it. The connector now reads back and reports
(`after` / `verified`) rather than asserting success, and deliberately does **not**
judge a mismatch as failure — on a commandable object a higher priority legitimately
holds the value, and only the operator knows the priority scheme.

⁸ **This row was "sessions are impossible" for one day, and the fix was a pin.**
asyncua 1.x sent a `ServerUri` in CreateSession that OPC UA Part 4 §5.6.2 says is
set only when the endpoint has a `gatewayServerUri`; the .NET stack enforces it
with `BadServerUriInvalid`, so browse/read/subscribe could not run at all. asyncua
2.x makes the field opt-in, and the package moved to `asyncua>=2.0,<3` on
2026-08-02 — **64 existing OPC-UA tests passed unchanged**, so the migration was
the pin plus the version strings the skills quote.

Two things only a vendor stack could teach, both now pinned by tests:

- **Certificate trust is enforced, and the connector's `certificate` verdict is
  the one that gets produced.** The in-process `asyncua` server runs a permissive
  validator that accepts any client certificate, so that whole verdict class had
  never been produced by something that enforces it.
- **A trusted certificate is still refused if its SAN URI does not match the
  ApplicationUri the client announces** (`BadCertificateUriInvalid`). `asyncua`'s
  server does not check this, so a certificate minted against an in-house test
  server can be trusted by a vendor server and still fail — a site-visit-shaped
  surprise, now a test.

Harness caveat worth keeping: the promotion into the trusted store must be
performed **inside the server's own filesystem**. The identical file written from
the host across a macOS bind mount leaves the session refused (measured, 30s+),
while `docker exec` copying it is honoured on the next connect.

Pointing at that server also surfaced **two thread leaks** in the diagnostics
path, both of which hung the process rather than failing: the failed-connect
branch returned its verdict without disconnecting, and `_build_opcua_client`
abandoned an already-constructed client if anything after asyncua's constructor
raised (a locked secret store, a bad security string). `asyncua.sync.Client`
starts a **non-daemon** thread loop in that constructor, so `iaiops doctor` never
returned to the prompt and an MCP server accumulated one thread per failed
diagnosis. Both are fixed and pinned by a subprocess test — mocked
clients cannot see this, because a fake `disconnect()` is a no-op either way.

⁷ **PROFINET stopped being mock-only without any new hardware — and the move
found a documentation defect.** A veth pair plus a raw-socket responder was all it
took; the earlier note that lumped this with EtherCAT was wrong because DCP is
request-response over Ethernet, so the missing half was a *responder*, not a
device. What the round-trip showed: `pnio_dcp.Device` (1.2.0) exposes only
name_of_station / MAC / IP / netmask / gateway / family, so **`vendor_id`,
`device_id` and `device_roles` are always empty** — the station sends DeviceID and
DeviceRole blocks and the client drops them. `profinet_asset_inventory`'s
`io_controller_count` is therefore structurally 0, which the tool documentation had
promised otherwise. The mocked tests could not see it: their fake device had the
attributes invented for it. The connector and tool docs now say so, and the live
test asserts the emptiness so a future pnio-dcp that fixes it turns red.

³ **The S7 bit test does not cover our bit handling.** Mutation testing showed pyS7
*coalesces* neighbouring bit tags into one byte read and extracts the bits itself.
The test pins the connector's address construction plus pyS7's extraction; the
harness's single-bit branch is dead on that path and says so.

## Energy package (`iaiops-energy`)

| Protocol | Rung | Test | What actually runs | Not covered |
|---|---|---|---|---|
| **IEC 60870-5-104** | 2a | `test_iec104_live.py` | Real `c104` client↔server: general interrogation returns seeded points with quality, bad IOA → `found=False` with **no fabricated value**, server-side capture proves **no control ASDU** is ever issued | Physical RTU; control direction (deliberately absent) |
| **DNP3 / IEEE 1815** | 2a | `test_dnp3_live.py` + `scripts/build_pydnp3.sh` | Real **opendnp3** outstation: `is_online()` reflects the real channel state, integrity poll returns the seeded binary/analog/counter database by class | Physical RTU; control direction (deliberately absent) |
| **IEC 61850 MMS** | 2a | `test_iec61850_live.py` | Real **libiec61850** MMS server over ISO-on-TCP: logical-device browse, seeded measurand read, bad reference → MMS data-access error rather than a fabricated value | Physical IED; GOOSE / SV (out of scope) |

All three run on **every CI build**, and a skipped live test **fails** the build.

## The MCP interface itself

| Area | Rung | Test | What actually runs | Not covered |
|---|---|---|---|---|
| **MCP over stdio** | 2a⁹ | `test_mcp_stdio_live.py` | The SDK's own `stdio_client` + `ClientSession` against the real `mcp_server.server:main` entrypoint as a subprocess: initialize handshake, `list_tools()`, a JSON-RPC tool call, a connector failure arriving as readable content rather than a session-killing protocol error, **the `ToolAnnotations` a client receives**, **what `IAIOPS_NO_EGRESS=1` withholds as seen from outside**, and `IAIOPS_MCP` profile selection | Any client other than the reference SDK; Claude Desktop / IDE hosts; TLS termination and an authenticating gateway in front of the HTTP transports |
| **MCP over HTTP/SSE** | 2a⁹ | `test_mcp_http_live.py` | The SDK's `streamablehttp_client` and `sse_client` against the real entrypoint run as a subprocess under uvicorn: initialize, `list_tools()`, a tool call whose connector failure arrives as content, and **the IP-allowlist middleware 403ing a client outside `IAIOPS_ALLOWLIST_IPS`** — a control that exists on no other transport — with an unconfigured server proving it is off by default | TLS; a real gateway in front; clients other than the reference SDK |

⁹ **Both MCP rows carry the SECS/GEM caveat (note ⁴), and for the same reason.**
The server under test is ours, and the frames on both sides are produced by ONE
third-party library — `FastMCP` from the `mcp` SDK on the server, the same SDK's
client in the test. That earns 2a for *our* code (the SDK's own client parses
what our server emits, and a wrong tool schema or a broken profile gate shows up
immediately), but a misreading INSIDE the SDK would satisfy both ends. **Partly closed 2026-08-02:** the TypeScript SDK now drives the same server
(`test_mcp_second_impl_live.py`) — another language, another codebase — and the
annotations promise is asserted through its parser rather than the Python one's.
It immediately found `serverInfo.version` reporting the MCP SDK's version rather
than this package's. What is still open is a real HOST (Claude Desktop, an IDE),
which exercises rendering and consent flows a bare client does not.

| **MCP, second implementation** | **2a** | `test_mcp_second_impl_live.py` + `tests/mcp_ts_client/` | The **TypeScript** SDK (`@modelcontextprotocol/sdk`) spawning the real entrypoint over stdio: initialize, `list_tools()`, a tool call whose connector failure arrives as content, the session surviving it, `serverInfo`, and **the tool annotations read by a parser nobody here wrote** | A real HOST (Claude Desktop / an IDE) — rendering and consent flows a bare client does not exercise |

Until 2026-08-01 nothing drove this at all — every test called tool functions
in-process, so the product's **primary interface** was unexercised. Two of the
assertions above had previously been checked against our own registry, which is not
where a client looks. The network transports followed on 2026-08-02: they are what
`deploy/margo` and the IGEL submission actually expose, and the allowlist middleware
had never answered a request from a client that was not on the list.

## Egress — the paths that ship data off-box

| Sink | Rung | Test | What actually runs | Not covered |
|---|---|---|---|---|
| **NATS** | 2a | `test_egress_live.py` | A **real NATS broker**; published messages are read back off it by a real subscriber (subjects and payloads), plus a bounded-failure assertion against an unreachable broker. Runs on every CI build since 2026-08-02 — before that the gate started no broker, so this row was true of local runs only | Auth/TLS; JetStream; a real plant bus under load |
| **InfluxDB** | 2b | `test_egress_live.py` | A real HTTP endpoint recording exactly what the sink emits: measurement, value, bucket/org query, `Authorization` header, and that five points become **one** request | A real InfluxDB server accepting the line protocol; v1 vs v2 differences beyond the endpoint shape |
| **IoTDB** | **2a**⁶ | `test_tsdb_live.py` | A real **apache/iotdb 1.3.2**: sink write → reader read-back, time-bound and tag filters applied server-side, the `LAST` and aggregate result shapes parsed, non-numeric points skipped, endpoint filter refused | A vendor/clustered IoTDB; schema templates; IoTDB 2.x |
| **TDengine** | **2a**⁶ | `test_tsdb_live.py` | A real **taosd 3.3.5** over **all three transports** — native (libtaos), REST and WebSocket (taosAdapter :6041, no vendor library): the `value` reserved-word DDL, auto-sub-table INSERT…USING…TAGS, reader query/latest/coverage, `newest_first`, time bounds applied server-side | A physical/clustered taosd; retention/keep policies; taosAdapter behind TLS or auth |
| **SQLite / Parquet** | local | `test_sink_sqlite_local.py`, `test_export.py` | Real local files — no network counterparty exists to be wrong about | — |

⁶ **Both TSDBs moved from rung 1 to 2a on 2026-08-02, and the move cost two
product fixes** — which is the argument for making it, since "the client library
has the method we call" had been standing in for "the database answers us".

- **The IoTDB reader attributed one tag's value to another tag.** A wildcard
  `SELECT value FROM root.db.*` declares one column per series, and the reader
  zipped that header against each record's fields. A real IoTDB 1.3.2 returns the
  fields **compacted** under a `WHERE` clause — so a time-bounded query, i.e. the
  RCA path this reader exists for, returned the right numbers under the wrong
  names. Now `ALIGN BY DEVICE`, where every row carries its own device label.
- **The TDengine coverage query could never have run.** `MIN(ts)` / `MAX(ts)` on a
  TIMESTAMP column is rejected by taosd 3.x (`[0x2802]: Invalid parameter data
  type : min`), so `historian_coverage` against TDengine raised for every caller.
  Now `FIRST(ts)` / `LAST(ts)`.

Both had passing unit tests. The mocks had been written to match the parser, so
they agreed with it; the fakes now reproduce the shapes the servers actually
returned, recorded from the live runs.

## Cross-cutting (not protocol-specific)

| Area | Test | What it pins |
|---|---|---|
| Governance harness present | `test_server_governance.py` | Every registered tool carries `@governed_tool`; server refuses to start otherwise |
| Approval / MOC gate | `test_write_approval_contract.py` | All ten high-risk writes: denied without an approver **and the connector never reached**; runs with one; preview needs none. Mutation-verified |
| Credential redaction | `test_credential_redaction_contract.py` | No tool or CLI command audits a credential in the clear, both front-ends, plus runtime proof |
| Audit fidelity | `test_audit_status_fidelity.py` | A returned `{error, hint}` is recorded as an error, not `ok`; the circuit breaker is told the truth |
| Runaway / budget | `test_denied_retry_loop.py`, `test_budget.py` | A retried denial is eventually stopped; denials still cost nothing against the ceilings |
| Undo coverage | `test_smoke.py` | All ten high-risk writes declare an undo — no exemptions |
| Audit hash chain | `test_audit_integrity.py` | Tamper detection over the chain |
| Library binding contracts | `test_binding_contracts.py` | BAC0, IoTDB `Session`, taospy against **real libtaos** — the assumptions our sinks make |

## Edge packaging / Margo (2026-11-09–10)

| Subject | Executed evidence | Not covered |
|---|---|---|
| Published 0.33.0 OCI Application Package | Official Application Supplier CTT `dev` `f6e5ef4d` repeated on Open-test Ubuntu 24.04.4 x86_64: 67 checks, 61 passed, 0 failed; exact OCI digest, HTML report and SHA-256 in [`MARGO-CTT-VALIDATION.md`](MARGO-CTT-VALIDATION.md). Earlier macOS preflight agreed. OCI signature verified against the committed key, without Rekor inclusion proof. | The CTT does not exercise Symphony, a device, or running-workload telemetry. **It misses the 0.33.0 Compose component format mismatch:** direct YAML OCI layer instead of the rc.3 single-layer Compose Archive. |
| Pre-release 0.34.0 OTLP health exporter | Before release, `tests/test_margo_telemetry.py` sent protobuf metrics to a loopback HTTP receiver; the source change merged as #289 (`95fd4bf`). The released wheel was subsequently tested on Ubuntu, recorded below. | Sandbox Collector/WFM receipt remains pending. The CTT runtime observability row is unconditionally `NOT RUN`. |
| Pre-release 0.34.0 Compose Archive correction | Before release, `scripts/margo_compose_archive.py` produced a deterministic archive and ORAS 1.3.0 pushed it to a local OCI layout: digest `sha256:d039e785c7da7b30d905d080b37b5d1512403032b44447d2817e3ec95029b344`. The released signed component was subsequently checked in GHCR and pulled manually on the lab Compose host, recorded below. | A local OCI layout was packaging evidence only. A manual pull is not a sandbox agent pull. |
| Official sandbox preparation | Upstream setup and upload guide reviewed at `margo/sandbox` `64d7a743`; its full pinned checkout was relayed from Open-test to `test-llm`. `test-llm` was selected for WFM, snapshotted, configured to 8 vCPU and booted; `Open-test` was selected for the Compose host. Exact VM and direct-host trial evidence is [retained separately](evidence/margo/compose-host-v0.34.0-2026-11-09.md). | No Symphony, MIS, Harbor, sandbox device agent or Collector installed. WFM onboarding, deploy/update/delete and telemetry receipt remain `待核实`; sudo is the current setup gate. Direct Git on `test-llm` timed out, but source relay worked. |
| Released 0.34.0 channels and OCI artifacts | PyPI wheel SHA-256 `22f2d868960cb21402eb3da09700ec8939918e64403f18529d310e6d78c71a25`; release publish jobs for PyPI, MCP registry, five profile images, signed Margo package and Compose component all succeeded. Independent key verification accepted all five image tags and both OCI artifacts. The Compose component is a single tar.gz layer with rc.3 media types and annotations; exact digests and release tarball verification are in [`MARGO-CTT-VALIDATION.md`](MARGO-CTT-VALIDATION.md). | Signatures were checked without Rekor inclusion proof. Registry manifest and archive inspection do not prove a WFM/device pull. |
| Released 0.34.0 Application Supplier CTT | Unmodified upstream `dev` runner on Open-test Ubuntu 24.04.4 reported **FAILED**: 79 checks, 73 passed, 1 failed (`MARGO-APP-OBSERVABILITY-004`), 1 not run, 3 not applicable, 1 info. It reads `${OTEL_METRICS_EXPORTER:-none}` literally. Docker Compose v2.40.3 rendered the exact published file to allowed `none` and `http/protobuf`. The [HTML report](evidence/margo/ctt-app-supplier-ubuntu2404-v0.34.0-2026-11-09.html) and [upstream #19](https://github.com/margo/conformance_test_toolkit/issues/19) retain the discrepancy. | This is not a CTT pass. The CTT runtime observability check remains `NOT RUN`; no WFM/device lifecycle was tested. |
| Released 0.34.0 wheel OTLP receiver | The verified PyPI wheel with `[telemetry]` extra was installed in an isolated Python 3.12 venv on Open-test. `tests/test_margo_telemetry.py` passed 11 tests, including local protobuf receiver receipt of four allowed health metrics, no audit secret or OTEL header in the export, no-egress suppression and public endpoint rejection. | A loopback test is not receipt by the sandbox Collector or a deployed Compose device. |
| Released 0.34.0 factory image smoke | Open-test pulled `ghcr.io/industrial-aiops/iaiops:0.34.0-factory` and ran the published image as UID 10001 with read-only root, tmpfs `/tmp`, no capabilities and no-new-privileges. Python imported the telemetry entrypoint, reported package version `0.34.0`, and returned `None` with metrics disabled by default. | This checks the published container import and default-off path only; no MCP service, WFM or sandbox Collector was started. |
| Sandbox update state retention probe | At upstream sandbox commit `64d7a743`, both Compose clients use `down --volumes` during update. A Docker Compose v2.40.3 probe on Open-test created a named-volume marker, ran `down --volumes` then `up -d`, and observed the marker missing. Filed [sandbox #490](https://github.com/margo/sandbox/issues/490). | This proves the Compose command's state-loss behavior, not an end-to-end WFM update. No sandbox service was installed. |
| Released 0.34.0 manual Compose-host trial | On Open-test, ORAS 1.3.0 pulled the published Application Package and Compose Archive by their recorded GHCR digests. The extracted Compose file started the published factory image and reached `healthy`; unauthenticated MCP returned 401 and authenticated `initialize` returned 200 with version 0.34.0. A named-volume marker survived `up --force-recreate`; test containers, volume and ephemeral secrets were removed. Full commands, digests and limits are in the [trial record](evidence/margo/compose-host-v0.34.0-2026-11-09.md). | This was a direct ORAS/Docker Compose run, not deployment by Symphony or the sandbox device agent. Update health was not awaited after recreate; no sandbox Collector or OT equipment was tested. |
| Released 0.34.0 container OTLP receipt | A second Compose run on Open-test opted in to OTLP and exported a 259-byte protobuf request to a receiver bound to the private Docker bridge. It contained exactly the four declared health metrics and only `service.name` as resource attribute; random test MCP token and master password bytes were absent. The [raw request](evidence/margo/otlp-metrics-v0.34.0-2026-11-09.pb) and [trial record](evidence/margo/compose-host-v0.34.0-2026-11-09.md) retain the evidence. | This is a local receiver, not the sandbox Collector. No OT data, WFM or commercial device was involved. |
| Official sandbox onboarding and deploy | `margo/sandbox` `64d7a743` ran with Symphony/MIS/Harbor on `test-llm` and the official Compose device agent on `Open-test`. WFM listed the device `ONBOARDED`. The released 0.34.0 Application Package was imported from lab Harbor without changing its OCI manifest digest. A corrected deployment description was accepted, the agent fetched the published Compose component from GHCR, WFM reached `INSTALLED`, and the container was `healthy`. Unauthenticated MCP returned 401; authenticated `initialize` returned 200. [Exact lifecycle evidence](evidence/margo/sandbox-wfm-compose-v0.34.0-2026-11-10.md). | This is the official **reference sandbox**, not a commercial WFM or immutable host. The sandbox's generated `servicePort` override was invalid and its CLI falsely printed success on WFM HTTP 500 ([sandbox #491](https://github.com/margo/sandbox/issues/491)); a corrected lab YAML was used. Random test-only secrets were injected through the device-agent environment, not through the package or WFM description. |
| WFM-deployed OTLP and deletion | A second sandbox deployment with OTLP parameters reached `INSTALLED` and `healthy`. Standalone official OpenTelemetry Collector 0.164.0 received the four declared process/audit metrics. Deleting both deployments left WFM with zero deployments and the device with no iaiops container or named volume; the test secrets were removed. | The optional sandbox Jaeger/Prometheus/Grafana/Loki stack was not installed. The CTT runtime observability row remains `NOT RUN`; its 0.34.0 static check still fails as reported above. No real OT traffic was involved. |
| In-place update and state retention | Reapplying a deployment with the same name returned a **new** ID rather than updating the original. A marker in the original named volume disappeared when that deployment was deleted. [sandbox #490](https://github.com/margo/sandbox/issues/490) separately tracks the Compose client's `down --volumes` update path. | No in-place update or state-preserving update was verified. Do not treat delete/recreate as an update pass; preserving the on-box audit/secret store remains `待核实`. |

## Still testable — the follow-up register

Kept here rather than in a chat log so it survives. Ordered by what a reader should
pick up first. Everything above the line is *doable*; everything below it is not, and
saying so is the point.

### Doable, not done

**Every item this list opened with was cleared on 2026-08-02** (they are compressed
below). What follows is what those six left behind — smaller, but named here for the
same reason: so nobody has to reconstruct it.

1. ~~**Migrate to `asyncua` 2.x**~~ **Done 2026-08-02** — `asyncua>=2.0,<3`; the 64
   existing OPC-UA tests passed unchanged, and `test_opcua_thirdparty_live.py` was
   rewritten from "sessions are impossible" to the reads themselves (note ⁸).
2. ~~**TDengine's HTTP / WebSocket connectors**~~ **Done 2026-08-02** — `transport=`
   selects native / rest / websocket; the last two need no vendor library and run the
   same round-trip assertions in `test_tsdb_live.py`. They also found a defect the
   native client hid: every statement relied on a sticky `USE`, which REST (stateless
   per request) and WebSocket (database in the DSN) both refuse — the SQL now names the
   database explicitly.
3. ~~**Certificate-trust enforcement**~~ **Done 2026-08-02** — both directions against a
   strict opc-plc (`test_opcua_cert_trust_live.py`), including the SAN-URI rule in
   note ⁸. What is left of this entry: a **real PKI** — a CA-issued certificate, an
   issuer chain and a CRL, rather than self-signed peers — and GDS/push provisioning.
4. **EtherNet/IP breadth** — **partly done 2026-08-02**: program-scoped tags (list +
   read + write, and the connector now actually *asks* for them — see the row) and PCCC
   **ST** string files are live. Still open: **UDT / structured tags** (needs template
   upload in the harness), **A** (ASCII) files, PLC-5-specific addressing, and a PCCC
   route bridged through a ControlLogix backplane.
5. **MTConnect ≥2.0 schema** — the 2b harness speaks 1.7; the 2a agent serves 2.0 (`SchemaVersion = 2.0`), so the ≥2.0 gap is closed for parsing and remains open only for a machine-tool vendor's own dialect.
6. ~~**Truncation keeps the OLDEST samples, everywhere.**~~ **Done 2026-08-02** —
   `SampleFilter.newest_first` is pushed into all three readers' `ORDER BY` (not
   faked by reversing in Python; the live tests assert *which* samples came back),
   and the RCA pre-incident window sets it. Rows still return oldest→newest, so no
   caller changed. Default stays oldest-first for the general query API.
7. ~~**A second MCP implementation.**~~ **Done 2026-08-02** — the **TypeScript**
   SDK drives the real entrypoint (`test_mcp_second_impl_live.py` +
   `tests/mcp_ts_client/`), which found `serverInfo.version` reporting the MCP
   SDK's version instead of this package's. What remains of note ⁹ is a real HOST
   (Claude Desktop / an IDE), which is a different question from a second client.

### Cleared on 2026-08-02

Kept as one line each, because "this was tested and here is where" is the part worth
carrying; the notes above hold the detail and the defects each one found.

- **PROFINET-DCP** mock-only → **2b** on a veth pair (note ⁷).
- **EtherNet/IP PCCC + Micro800** mock-only → **2b** (`test_eip_pccc_live.py`), which
  also closed this connector's "wire-level error never reached" gap.
- **IoTDB + TDengine** rung 1 → **2a** (note ⁶) — two reader defects fixed.
- **MTConnect `/assets`** — now part of the live-agent round-trip.
- **The MCP HTTP/SSE transports** → **2a**, including the IP allowlist (TLS and a real
  gateway in front stay out of scope by HLD decision **D7**).
- **OPC-UA vs a third-party stack** — answered, and the answer was no (note ⁸); two
  thread leaks fixed on the way.

### Not doable, and why

- **EtherCAT.** `pysoem`/SOEM drives a real NIC with distributed-clock cyclic exchange
  against real slaves. **No software simulator exists.** Do not keep proposing live
  tests for it. (PROFINET was in this list once — see note ⁷ for why it did not
  belong. The difference is real: DCP is request-response, so a responder suffices;
  EtherCAT is a cyclic frame passed slave-to-slave in hardware, and a responder is
  not what is missing.)
- **2c → 2a for FINS, HART-IP's transport, and IO-Link.** There is no third-party
  counterpart to test against; only real gear (rung 3) can lift them.
- **BAS (Metasys/Niagara) and Ignition.** Vendor REST APIs — only a real supervisory
  controller or gateway moves them.
- **Rung 3, everywhere.** Hardware-gated by definition — it needs a field
  partner, not more code. The README's *Beta testing & co-creation* section
  says how to reach one of us.

### Open questions carried forward

- **Does real fab equipment reconnect the way secsgem does?** Repeated short-lived HSMS
  sessions fail against `GemEquipmentHandler`; HSMS's T7 timer makes it plausible for
  real tools, and equally plausible that it is specific to secsgem. **Not asserted
  either way** — the harness sidesteps it with a process per test.
- **Does a real BACnet controller accept `bacnet_write_property`?** The virtual device
  does not, at any priority. Untested in both directions.
- **`bacpypes3` and `secsgem` both keep module-level state** that makes a second
  device/handler in one interpreter unreliable. Worked around (one session sequence,
  one process); not diagnosed upstream.

## Scan evidence V1 — worktree verification (2026-10-30)

2026-11-09 merge review: restored the historical flat OPC UA model, EIP
firmware/revision and S7/IO-Link hardware-version fallback fields for existing
store and HTML report consumers. The public exchange still labels source UUIDs,
hardware and reported revisions separately and does not promote a hardware
fallback into firmware. The HTML report now calls its ambiguous columns legacy.
The `os.link` unsupported-media path has an O_EXCL reservation and replace
fallback. Focused discovery/export/report tests: 111 passed. No FAT/exFAT/SMB
medium was mounted in this environment; the actual removable-media check stays
`待核实` and is required before merging the V1 PR.
The wider scan/runner/store/CLI suite passed 208 tests; full Ruff check and
format check and Bandit Medium+ passed.

2026-11-08 CI gate follow-up: Python 3.11 failed twice in the existing live
MQTT tap test because a single publish could precede subscription activation.
The helper described repeated publishing but did not perform it. Its test
setup now republishes while waiting; this tests delivery after the subscription
is ready without weakening the assertion that a stopped publisher becomes a
stale-reading refusal. On commit `72943a5`, the real-broker CI and all six PR
checks passed: Python 3.11 and 3.12 each reported 4920 passed, 38 skipped.

2026-11-08 contract review: a mocked IO-Link master response was projected
through the real identification and export code. Vendor, model and name now
retain raw values and source fields; the model fallback reports the actual
`productcode` or `devicefamily` branch. The S7 `ModuleName` fallback also
records its chosen source. Focused scan-evidence and identification tests
passed (77); the wider scan-evidence/store/runner/CLI/identification set passed
(174), as did full Ruff check, Ruff format check, and Bandit Medium+.
This is a code-path check, not a physical IO-Link/S7 device test.

2026-11-08 lab preflight: `scan plan` for one authorized Ubuntu `Open-test` VM
emitted no packets and previewed six TCP connects under `legacy-safe`. `scan run`
then recorded exactly six connects, one live host, zero identified industrial
devices, and a `partial` verdict because the local ARP cache could not be read.
`scan export` wrote that stored scan, and the standalone stdlib validator accepted
the JSON. The export preserved `partial` and the live host, reported
`truncated: false`, and produced subject SHA-256
`41654c7f7f5425fd5d3284e15301660f7744b5ec71225d9c8636de7fb235c92a`.
The focused scan evidence/store/runner/CLI tests passed (109), as did Ruff check
and format on changed Python files. This VM has no industrial protocol service:
the run proves the real scan → store → export → validate path, not a device
identity, platform import, or physical-device support claim.

2026-11-04 rebase review: the branch rebased cleanly onto `origin/main` at
`dca4bdd`. Focused scan evidence/store tests passed (41). `ruff check .`,
`ruff format --check .`, and Bandit Medium+ passed. A full local run reported
4886 passed, 49 skipped, 10 failed: one test requires this Mac's ARP cache to
produce output, while nine live MCP HTTP tests received 502 from the local
loopback path. These failures do not establish a product regression; Linux CI
is needed for an independent full gate. The platform-import and authorized
physical-device gaps below remain open.

`tests/test_scan_evidence_v1.py` exercises stored scan → offline export →
independent stdlib validator, repeat export digest, old-row unknown fields,
same-ID conflict, atomic no-overwrite, version/tamper/duplicate rejection and
CLI no-network behavior. Samples in `tests/data/scan_evidence_v1/` are **self-built
fixtures**. No asset-platform importer or authorized physical device has been
tested; V1 contract integration and the first field-device support claim remain
`待核实`. This section records worktree verification, not a release.
Release review also exercised L1-to-L2 abort isolation and L2 abort reporting
for both a partial host list and an abort on the final host
(`tests/test_discovery_runner.py::TestAbortIsStructural`). Those tests use
injected probes; they do not establish device behavior.
Release-review gates on this worktree: `pytest` **4894 passed, 49 skipped,
1 deselected** (`test_the_local_cache_parses_without_notes` depends on this
machine's empty `arp` output); `ruff check .`, `ruff format --check .`, and
`bandit -q -r iaiops mcp_server -ll` passed. The gate does not close IA-06:
there is no asset-platform importer integration or authorized physical-device
sample in the accessible workspace.

> **This file records evidence, not intent.** Every row says what was executed, by
> which test, at which rung of the ladder in
> [`PREVIEW-VERIFICATION.md`](PREVIEW-VERIFICATION.md) — and what was **not**.
> If a claim here cannot be reproduced by running the named test, the claim is wrong
> and should be deleted rather than softened.
>
> Last updated **2026-08-02** (third pass: four independent reviews of the day's
> work found three more product defects — an RCA pre-incident window diluted to
> its oldest samples on any historian with many tags, an IoTDB header whose
> unrecognised column names failed silently, and a malformed `endpoint_url` that
> still leaked a thread — plus a CI gate that checked container banners instead
> of the ports the tests actually connect to, and two rung labels that claimed
> more than they had. All fixed; see the 0.21.1 CHANGELOG entry.)
>
> Previously updated **2026-08-02** (second pass the same day: the two historian TSDBs
> went from rung 1 to 2a, which cost two product fixes — see note ⁶ —
> **PROFINET-DCP went from mock-only to 2b** on a veth pair, which cost a
> documentation fix — see note ⁷ — **EtherNet/IP's PCCC and Micro800 routes joined
> its Logix route at 2b**, **the MCP network transports and MTConnect `/assets`
> joined the live set**, **OPC-UA met a third-party stack for the first time** and
> cost two thread-leak fixes plus a documented interop wall — see note ⁸ — and the
> NATS live tests now have a broker on every CI build instead of skipping). The
> follow-up register at the bottom is the durable list of what is still worth
> testing, what is not, and the open questions — it is there rather than in a chat
> log so it survives the session that produced it.
>
> Previously updated 2026-08-01, after a code review of the day's changes found a
> harness bug that made this file's S7 row overstate (WORD reads returned silently
> wrong data), a test whose docstring described a wire path that never runs, and a
> protocol classified one rung too high. All three are corrected below and the
> corrections are visible rather than quietly folded in.
