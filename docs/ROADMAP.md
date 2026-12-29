# Industrial-AIOps — Roadmap (pending features)

## Scan Draft refresh — 28 December

PR #281 now includes main `2fc8e18`; 212 focused cases and changed-source static
checks pass. The old MQTT retry workaround is superseded by main.
[Review, exact scope and acceptance gaps](SCAN-EVIDENCE-REVIEW-2026-12-28.md).
Stacked #284 now includes the refreshed parent; 231 related cases and installed
candidate CLI checks pass. IA-06 importer/device/no-hard-link media gates remain
open; no release or merge.


## Four-direction execution — 28 December

[Four-direction results](community/2026-12-28-four-directions.md): dependency #313–#316 merged, #317 held for EtherCAT;
Sparkplug broker-restart defect fixed and merged through #323 (`3120ca5`); Fledge jobserver #1758
and OPC multipart #329 submitted after original/fixed controls. SEAPATH 835 native
unit tests and six actual timer/exporter synthetic cases pass; old draft retired
as already covered upstream. Track upstream review, release/field gates and
Galaxy/Molecule separately. No new product edition, protocol or package release.


Current #295 overlap and live acceptance gaps: [review](community/PR295-REVIEW.md).
Independent eKuiper/Tahu demos passed the scoped installed-wheel live gate;
final-head CI/review passed and source merged via #295 (`d8192a3`). Parent-death/history/readiness core fixes
are already released. Current contribution states: [ledger](COMMUNITY-CONTRIBUTIONS.md).

> Backlog of features to add over time. Grouped by priority. Add to this list as
> ideas land; pull items into a release when picked up. The scan exchange design
> is in [HLD §18](HLD.md#18-资产平台-v1扫描证据离线交换).

## P0 — 资产平台 V1 扫描证据离线导出（2026-10-29 立项；开发中、未发布）

目标：现场工程师运行已有 `scan` 后，导出可版本化、可校验、可解释的 JSON，供资产平台离线导入。复用 `ScanResult`、`save_scan/load_scan`；不重写扫描引擎，不新增探测报文，也不让平台读取本地 SQLite 或解析 HTML。基座负责采集证据及交换契约；平台负责永久资产 ID、跨观察合并、人工确认、业务归属、权限与变化任务。此项为基座通用能力，不加企业 license gate。实施前检查并隔离已有工作树修改。

依赖顺序：**IA-01 + IA-03 契约与身份语义 → IA-04 + IA-05 存储元数据与稳定性 → IA-02 离线导出 → IA-06 契约联调与发布**。平台可先用共享样例设计导入，但不能以样例代替正式导出或真机验证。

**分支进度（2026-11-09，未合并、未发布）：** §18 HLD 已先更新；IA-01～IA-05 的
基座实现与自建样例位于草稿 PR #281 `feat/scan-evidence-v1`，仍待契约评审。IA-06 的正式平台
导入联调和获授权真机样本尚未完成，因此验收框保持未勾选，不宣称 V1 已交付。

**发布审核（2026-11-09）：暂不发布。** 自动化检查结果见
`VERIFICATION-RECORD.md`。恢复发布审核前，须取得资产平台
正式导入入口并完成真实导出文件的契约联调，另以获授权的真实目标设备样本核对
首个设备支持声明。两项证据补齐后再复核、升级版本并发布；本分支未打标签或
发布 PyPI，不得将草稿 PR #281 写成已交付。

- [ ] **IA-01 — 扫描交换格式 v1 与独立验证器。** 单个 JSON 文件，显式格式种类/版本、生成器版本、来源声明、原始扫描 ID、导出时间、观察时间窗、站点/采集域声明、请求范围与排除项、执行状态、错误/截断、完整 hosts 与逐协议身份依据。只承诺明确选定的公共字段，不直接暴露内部 dict；未知值保持未知。扫描 ID 仅在来源命名空间内有效，文件本身不授予平台工厂访问权。定义未知字段、旧版本迁移和不支持主版本的拒绝规则；有效、部分、中止、无设备、重复身份等样例由基座与平台共同校验。
- [ ] **IA-03 — 身份字段语义。** 首轮核对 OPC UA、Modbus、S7、EIP，再按首个现场调整。固件/软件版本、硬件版本、物理序列号、来源设备 ID、实体类型分别表达，并保留可得的逐协议原始值与字段来源；未知不猜。扫描交换格式不把 S7 `HardwareVersion`、IO-Link `hwrevision` 当固件，也不把 MTConnect UUID 当物理序列号；旧扁平字段保持兼容并在报告标为 legacy。核对 `discovery/identify.py` 与 `brain/asset_inventory.py`；样例注明真机、第三方模拟器或自建 fixture。
- [ ] **IA-04 — 可比较性与证据状态。** 区分未请求、已请求未执行、成功、被拒、不支持、超时、缺依赖、未知；区分请求范围、实际尝试、排除项、部分/中止/截断。逐字段证据可回指协议身份记录；没有精确观测时间时只给扫描时间窗。`ok` 不等于发现全部设备，空扫描不等于全厂无资产；平台不能据此虚构 100% 覆盖。
- [ ] **IA-05 — 来源标识与重导出稳定性。** 建立或复用持久来源标识，规定重装、配置复制和迁移语义；人工指定来源仅是声明，不是认证。相同来源 + 扫描 ID 的重复导出保留同一观察主体，导出时间可变；主体指纹只用于完整性/幂等，不证明现场真实性，也不合并不同扫描。保留序列号前导零。先处理当前 `scan_id_for` 仅按部分计划字段生成 16 位 ID、`save_scan` 同 ID 覆盖记录的冲突风险：同 ID 不同主体必须报冲突，不得静默覆盖。旧记录缺失的元数据或原始值标未知，不反推。
- [ ] **IA-02 — `iaiops scan export <scan-id> --out scan.json`。** 从指定 ID 的 `load_scan` 生成 IA-01 产物，不默认选最近扫描；离线执行、不改扫描数据库。沿用 CLI 统一治理与审计，明确本地文件写和网络外发的区别；CLI 与将来 MCP 的路径规则分别适用。输出先写临时文件、校验后原子完成；默认不覆盖，显式确认才可覆盖。无记录、错误 ID、禁止路径和中途失败给清楚错误且不留下貌似完整的文件。
- [ ] **IA-06 — 安全、契约、离线联调及发布。** 覆盖凭据/错误字符串脱敏、异常与超大字符串、严格类型（不以 `default=str` 掩盖）、路径、原子写、版本兼容、无网络执行、重导出幂等及冲突。验证“扫描记录 → 正式导出 → 独立校验 → 平台导入”，并以获授权的目标设备样本核对首个设备支持声明；模拟器和 fixture 不算真机。发布前按本仓要求运行 pytest、ruff check、ruff format --check、bandit，并更新 README、CHANGELOG、命令说明和 `VERIFICATION-RECORD.md`。

**P1（不阻塞 V1）：** `scan run --export` 快捷入口复用同一导出实现；`scan validate <file>` 现场自检 CLI。两项在草稿 PR #284 `feat/scan-evidence-p1-cli` 上开发，依赖 V1 契约，未发布；其余按客户优先级补更多设备样例，明确密钥登记/轮换/撤销后再考虑来源签名与离线验签，受限执行器或出站上传另行设计。首版不加入平台 Web/数据库、后台常驻扫描器、资产合并或白名单 Agent/策略发布。工作量待契约和首个样本明确后估算。

## Community verification maintenance

The [Sparkplug lifecycle follow-up](community/2026-12-28-sparkplug-lifecycle.md)
reproduces a released 0.37.0 reconnect defect and verifies an unpublished source
fix. Broader EoN/TCK, TLS and physical validation remain separate.

[27 December Margo current-target results](community/2026-12-27-margo-rerun.md)
and [Fledge actual-service synthetic results](community/2026-12-27-fledge-live.md)
close scoped local/fork-CI and single/window callback gates. Keep actual WFM/device,
Fledge released-version controls and customer validation in the owning
[community worklist](COMMUNITY-WORKLIST.md). No new product protocol or release.

The [Fledge cleanup follow-up](community/2026-12-28-fledge-cleanup.md) closes the
scoped current-develop synthetic cleanup gate; upstream #111 review remains open.

## CI efficiency and maintenance

[Execution plan and live backlog](EXECUTION-PLAN-2026-12-27.md): execute ready work
sequentially now; calendar lab slots remain conditional on access.

[Scope policy, retained timings and follow-up worklist](CI-MAINTENANCE.md).
Conservative first increment: prose-only PR checks; all code/unknown changes and
main pushes remain full. Daily/manual full runs and weekly dependency batches
are active on main; the first dependency cycle has opened #313–#317.

- [x] Implement complete-PR routing with full fallback, required-check failure
  propagation, existing documentation contracts and routing/timing regressions.
- [x] Add JUnit/duration summaries, 14-day artifacts and daily/manual full CI.
- [x] Configure bounded weekly tooling/utility/action updates; protocol/MCP/crypto
  SDKs and major versions stay separate, with no automatic merge.
- [x] Source review/integration: #312 (`2f04a0d`), followed by #310 (`e35087f`); combined 238-case review and replay pass.
- [x] Close [native TDengine loading](TDENGINE-NATIVE-CI.md): #318 merged, full CI passed; 25 integration cases passed / zero skipped, including all four native checks.
- [x] Observe the first dependency cycle (#313–#317); review major actions and protocol SDKs individually.
- [x] Observe schedule-event full run 52269929517; all eight selected jobs pass.
- [ ] Collect ten runs and use measured slow cases before reducing module tests.

## Pharmaceutical / laboratory capability plan

[Detailed phases and packaging decision](PHARMA-LAB-ROADMAP.md): keep the existing
monorepo/pharma edition; develop laboratory evidence as a separate capability
inside the same repository, using short-lived feature branches. No new package,
permanent fork, public CLI/MCP surface or lab-specific enterprise feature today.
PH-1 contract hardening → PH-2 authorized export adapter → PH-3 audited CLI →
PH-4 actual context pairing → optional PH-5 MCP. Customer validation and future
package-extraction gates are separate, unchecked tasks.

## Lab result evidence demo — scoped MIT candidate, not released

Scope under HLD §8.3 rules 1/2/4: one local invocation checks declared synthetic
experiment context and exports an unsigned reproduction bundle. No new MCP tool,
protocol, device write, model dependency, real LIMS/CDS adapter or scientific approval.
[Contract / capability map](LAB-EVIDENCE.md), [working queue](LAB-EVIDENCE-WORKLIST.md).

- [x] L-E1: reuse audit, output-path validation and canonical evidence serialization;
  add an operator-run synthetic result/context/attachment check with separate
  technical evidence status and supplied scientific labels.
- [x] L-E2: preserve negative results, missing/stale/ambiguous evidence, overlapping
  context events and versioned retries; export HTML/JSON/ZIP and bounded replay.
- [x] L-E3: local regression, audit failure refusal, tamper/duplicate/oversize archive
  checks and reproducibility; 59 combined local regressions and static checks pass.
  Source review reran these checks and reproduced all eight attempts. Original
  implementation CI passed all six jobs at `e94c02ed`; later doc-only integration
  is tracked by [PR #309](https://github.com/industrial-aiops/industrial-aiops/pull/309).
  No real workflow benefit or certification claim.
- [x] L-E4 / PH-1 local development: pure synthetic-only core contract/evaluator,
  strict fields/types, stable refusal codes/paths, UTF-8/trace/JSON limits and
  committed golden/failure fixtures. 147 combined local regressions pass; source
  review/CI/integration remain separate. [Contract](LAB-EVIDENCE-CONTRACT.md).
- [ ] L-C1: independently validate one authorized customer export and method/QC
  mapping with an assay owner. No outreach, customer data or field test in this task.
- [ ] L-C2: quantify evidence-preparation/investigation effort in a shadow pilot,
  then test reuse and purchasing preference against existing internal tooling.
- [ ] Organization workflows: enterprise reuse only after an actual requirement,
  target-roadmap entry and real counterparty review; no implementation here.

## Margo PR4 evaluation candidate

Separate application-supplier evaluation `0.37.0-pr4.1` reuses the unchanged
published iaiops 0.37.0 runtime. [Difference assessment](MARGO-PR4-EVALUATION.md)
and [working queue](COMMUNITY-WORKLIST.md). Core schema, local OCI/package checks
and local Docker evidence do not establish cross-vendor WFM/Target compatibility.
Publication/signing of evaluation artifacts, MIAF/platform pairing, Collector
reception and supported lifecycle acceptance remain open. No new protocol/tool.

## Process reasoning sequence — 2026-12-13 (0.37.0 release scope)

P-A1 first: a pure frozen-reference drift engine shared by CLI and governed MCP.
Use tabular CUSUM, EWMA and timestamp-based slope; invalid quality and gaps reset
monitoring. Thin/constant reference or insufficient contiguous evidence abstains.
Signals are statistical observations, not physical causes or calibrated risk.
Next: P-A1b TEP license/source verification and frozen evaluation, then P-A2 shift
brief. P-A3 requires a real operator assessment policy before implementation;
P-A4 pilot/commercial boundaries stay outside this public repository. No new protocol.

- [x] P-A1 local implementation and focused review: 62 tests passed;
  [contract and evidence](PROCESS-DRIFT.md). Main CI passed; official-package VM replay and field validation tracked separately.
- [x] P-A1b first bounded simulation evaluation: official V1 terms and three file
  checksums verified, fixed xmeas_9/run1 normal/IDV13 evaluation replayed. **9h27m
  post-injection delay**, not early-warning evidence. [Recipe](../demo/process-drift/tep/README.md).
  Raw/derived TEP files stay outside Git; full-dataset/field validation remains open.
- [x] P-A2 local deterministic shift brief: TEP drift/quality replay, explicit missing
  alarm/loop evidence, synthetic complete-composition regression. [Contract](SHIFT-BRIEF.md).
- [ ] P-A3 blocked on an actual operator/group assessment policy; no guessed ratios.
  P-A4 internal two-week pilot boundary drafted in the workspace, outside MIT;
  field access, customer confirmation and outreach are not performed.

## Community validation — updated 2026-12-07

[Weekend validation queue](community/2026-12-02-weekend-validation.md).
The scoped source/materials completion review is dated 2026-12-03 under
`demo/community/`. Failure exits, setup receipts and actual EasyCLI routing are
covered by 39 local regression tests passed during the authorized merge review
on 2026-12-07; Ruff and Bandit Medium+ passed. Required PR CI is separate.
Native plugin builds, upstream patch execution, lab tests and external submissions
remain deferred. Margo #92/#93 online reproduction
and Fledge real-plugin acceptance remain open.
Sparkplug/SEAPATH fixture observations are not hardware or service validation.

## P1 — Margo health-metric reception on a second platform (2026-11-22; NOT RUN)

Reuse the existing exporter (HLD §7.2.1); this is a package-verification task,
not an exporter rewrite. Compare the same signed application/component/image
artifacts on the reference Sandbox and an independent second Margo environment.
A candidate WFM on the same Sandbox is not that second vendor/platform.

The [Margo collector connection specification](https://docs.margo.org/specification/observability/collecting-workload-observability-data#connecting-to-the-opentelemetry-collector)
requires device injection of `HTTP_OTEL_EXPORTER_OTLP_ENDPOINT`. Released
[v0.35.0 telemetry](https://github.com/industrial-aiops/industrial-aiops/blob/v0.35.0/mcp_server/telemetry.py)
reads `OTEL_EXPORTER_OTLP_METRICS_ENDPOINT`; the same lookup remains in 0.36.0.
The existing `otelMetricsEndpoint` parameter maps to the latter variable. This
is a statically identified integration risk, **not a reproduced device failure**.
The [0.35.0 Sandbox record](evidence/margo/released-0.35.0-sandbox-2026-11-22/README.md)
and the 0.36.0 PdM/WFM trials do not contain Collector-reception evidence.

- [ ] Pin and verify the same signed package, Compose component and runtime image
  digests for both environments and every phase. Use configuration parameters only;
  no repackaging, source overlay, replacement exporter or rebuilt application image.
- [ ] Record platform/device versions, injected endpoint variables, descriptor
  defaults, actual application endpoint and local Collector configuration. Select
  a Collector address/port distinct from the application's hard-coded fallback so
  an accidental localhost match cannot mask missing mapping. Never export secrets.
- [ ] With explicit `otelMetricsExporter=otlp` and egress permitted only to the test
  Collector, first test device-default injection without an operator endpoint
  override. Record whether an actual platform mapping exists and what the Collector
  receives; do not infer success/failure from variable names or static CTT results.
- [ ] On the unchanged signed artifacts, explicitly set `otelMetricsEndpoint` to
  that same reachable private-IP/loopback Collector URL ending in `/v1/metrics`.
  Capture received OTLP/HTTP protobuf data for `iaiops.process.uptime`,
  `iaiops.audit.events`, `iaiops.audit.errors` and `iaiops.audit.available`.
  Run a synthetic governed operation to create a known audit-count change.
- [ ] Set the exporter back to `none`; after a bounded, recorded drain interval
  covering export/flush timing, verify no new **IAIops application** metrics arrive.
  Distinguish those metrics from ongoing platform/Collector telemetry. Use normal
  deletion/fresh deployment if the platform lacks parameter-update support.
- [ ] Inspect received payloads and attributes: process/audit health counters only;
  no OT point values/names, diagnostic text, audit rows or credentials. Preserve
  timestamped on/off receipts and reproducible commands with the artifact manifest,
  then remove test workloads/configuration and restore the device agent.

Acceptance is actual Collector reception when explicitly enabled and no new app
metrics after disabling, with unchanged signed artifacts and no OT data export.
Report device-default injection separately from the explicit-parameter path. This
would complement CTT PR #20's static-check evidence; it must not turn a CTT runtime
`NOT RUN` row into an asserted pass or be called formal Margo certification.

## 0.36.0 release verification (2026-11-22)

The P0 PdM evaluation/feedback workflow is included in 0.36.0. Release publication
and package-only Sandbox verification are complete: see the
[released 0.36.0 evidence](evidence/pdm/released-0.36.0-sandbox-2026-11-22/README.md).
Four feedback states, refusal paths and audit/maintenance references passed using
the official image and wheel. The earlier local candidate record remains historical.

## P0 PdM reproducible evaluation and feedback (2026-11-22; released 0.36.0)

MIT single-call/offline capability (HLD §8.3), using existing `pdm_forecast`,
`case confirm` and maintenance-log normalization. No device writes, model dependency,
automatic threshold adjustment, fleet dispatch or organization-level attestation.

- [x] Export a pinned evaluation bundle with exact input, declared asset/source
  group split, frozen threshold/policy revision, per-window forecasts and metrics.
  Reject split leakage and invalid clocks; missing/bad evidence is abstention,
  never a healthy negative. Report coverage, event recall, false alarms per scored
  observation-hour and bounded lead time; threshold ETA error is not physical RUL.
- [x] Define a versioned feedback contract binding evaluation/window hashes to
  existing cases and explicit maintenance records. Pending, confirmed, false alarm
  and inconclusive remain distinct; no inference can create a human label.
- [x] Run a synthetic degradation → case confirm → maintenance-feedback example,
  export its audit references, and test malformed/leaky/insufficient/contradictory
  evidence and policy denial. Benchmark ground truth is never auto-confirmation.
- [x] Review and run applicable regression, Ruff and Bandit gates. Physical PdM,
  public-dataset performance and calibrated lifetime uncertainty remain unverified.

Released command/contract: [PdM reference guide](../demo/pdm-feedback/README.md).
The scripted synthetic reviewer is not a real plant/human validation.

## 0.35.0 release verification (2026-11-22)

The diagnostic-card and MQTT acknowledgement fixes are included in 0.35.0.
Release publication and package-only Sandbox validation are complete: see the
[released 0.35.0 evidence](evidence/margo/released-0.35.0-sandbox-2026-11-22/README.md).
Prior source-overlay records remain historical, not released-package evidence.

## MQTT subscription readiness (2026-11-22; unreleased)

- [x] Reproduce the startup race: session returns before broker SUBACK, so a
  one-shot non-retained publish can be lost before the subscription exists.
- [x] Bound startup by target timeout and require a matching successful SUBACK;
  reject failed subscribe requests/denied acknowledgements. Keep stale-value refusal.
- [x] Replace publisher sleeps with PUBACK completion; test delayed/denied/missing
  acknowledgements.
- [x] Confirm the real-broker repeated run: five complete passes (20 tests).
  Remote CI is checked after integration; see the delivery run link.

## Sandbox diagnostic readiness reference scenario (2026-11-22; candidate, unreleased)

Scope: MIT single-installation capability under HLD §8.3. One Sandbox platform,
one synthetic conveyor-stop scenario and an explicitly human-declared point map.
No device writes, inferred tag roles, external model dependency or fleet governance.

- [x] Add a local diagnostic readiness card: show configuration readiness separately
  from evidence readiness for the named capability and exact observation window.
  Missing mapping, missing/invalid/stale samples or inconsistent timestamps must
  produce actionable gaps, never a definite root cause or a healthy-device claim.
- [x] Supply sufficient/insufficient synthetic evidence cases and expected results,
  using the existing analysis engine. Keep declared semantics and evidence provenance.
- [x] Export a local evidence bundle: raw inputs, window/assessment/diagnostic results,
  audit references and SHA-256 inventory; retain application/component/image digests
  and deployment/platform identity with explicit unverified/missing states.
- [x] Run offline regression, governance/brand/model-boundary checks and real Sandbox
  reference validation; record source/artifact pins and limitations. A candidate build
  or source overlay is not verification of the unchanged published 0.34.1 artifact.

Acceptance: the sufficient case yields a bounded, evidence-backed diagnostic result;
removing a required input yields insufficient evidence and no definite cause. Report
time-to-first-result with fixed prerequisites, plus downgrade/authorization checks.
Candidate `c04b732` implements `iaiops diagnostic-card`; see
[`demo/sandbox-readiness`](../demo/sandbox-readiness/README.md) and the
[actual Sandbox source-overlay evidence](evidence/margo/readiness-sandbox-2026-11-22/README.md).
No physical cause is inferred: the first capability observes stops/duration.

Second-vendor interoperability, organization-level signing/retention and full Margo
certification are excluded. OTLP receipt already has prior evidence; do not rebuild
it as a prerequisite for this first slice.

## Historical replay cache correction (2026-11-21; local main only, not released)

Offline synthetic protobuf replay reproduces historical metrics replacing live
values in the Sparkplug tap. The local fix excludes `is_historical` metrics from
the live-read cache, including its freshness timer. Regression coverage includes
NDATA/DDATA, metric names/aliases, history-only and mixed payloads, expiry and
recovery by a new live publish. Physical gateway store-and-forward and OEE
validation remain pending; see the dated verification record.

## Community participation and maintenance (2026-11-16)

Daily-work queue: [COMMUNITY-WORKLIST.md](COMMUNITY-WORKLIST.md).
Participation/PR ledger: [COMMUNITY-CONTRIBUTIONS.md](COMMUNITY-CONTRIBUTIONS.md).
Continue Margo;
explore Sparkplug/Tahu, Fledge, LF Energy FledgePOWER/SEAPATH and OPC Foundation
open-source projects through reproducible issues and small useful contributions.
These are planned participation directions, not completed registrations or integrations.
The worklist and the three prerequisite maintenance changes landed on main in
[PR #299](https://github.com/industrial-aiops/industrial-aiops/pull/299); no new package release was made.

### Community first experiment (2026-11-16; merged 2026-11-17)

[Entry points and evidence](community/2026-11-16-entry-points.md). Offline payloads
from a pinned external Tahu Python helper reproduced an iaiops child-device cache
remaining readable after NDEATH. The regression and parent-death refusal fix landed
on main in PR #300, not yet released. LF Energy and OPC UA runtime candidates remain pending;
existing upstream issues/PRs are linked to avoid duplicate work.

### Fledge notification probe (2026-11-17)

[Source/function execution report](community/2026-11-17-fledge-notification.md).
Five pinned upstream C++ enrichment cases preserve values under `reason.data`.
Full notification-service/delivery-plugin execution and version comparison remain
pending; do not call the issue an end-to-end reproduction or a Fledge integration.

### Community contribution drafts (2026-11-17; historical contribution)

[Prepared Fledge doc patch and PIVOT example probe](community/2026-11-17-contribution-drafts.md).
The Fledge patch was applied and its added RST rendered; it was submitted as upstream #1748.
PIVOT example inspection is not schema/protocol validation or typed-model generation.

### Community follow-up (2026-11-18; historical probe)

[Status and Fledge callback-boundary evidence](community/2026-11-18-follow-up.md).
Resolve Tahu's ECA account association through the user; do not change commit
identity speculatively. Native callback probe is not full service/plugin validation.

## Source handoff — joint production/traffic demo (2026-11-13)

Source handoff is now on main via PR #299, based on released 0.34.1.
The delivery branch is retained for existing links; this is not a new published
package/container feature:
`demo/joint-traffic/` provides a split-host synthetic Modbus fixture, read-only
TCP relay, existing governed CLI collection and a shared evidence timeline.
An application connection cutoff is contrasted with an observed production stop.
Actual monitor CSV import is manual; no proprietary monitor API is integrated.

Still pending external validation: Linux guest deployment, IMH/IMC runtime and
network visibility, actual monitor event export and clock alignment, and physical
devices. A software-only loopback test does not close those gaps.

## OT engineer trust — research findings → work items (2026-10-19)

Source: the user's market research (PLCtalk threads on GenAI writing PLC code and on
how engineers use AI; an integration-friction guide; a Medium SCADA-test-lab post).
**Evidence is anecdotal and self-selected** — a handful of forum threads; record link,
date and reply count per claim, look for counter-evidence, and validate with 3–5
field engineers before building beyond the minimal versions.

| Pain (as reported) | What iaiops actually offers | Gap → item |
|---|---|---|
| Engineers distrust AI writing PLC logic (wrong compatibility claims, unusable ladder) | No tool moves logic; ten MOC-gated value writes only | **D — done**: pinned by `test_no_plc_logic_writes.py` |
| AI does not know which program symbol is which field point | Live points + human-confirmed semantics (`tags export/apply`, D16); **program analysis is offline and not linked to live points** | **A** below |
| Accepted uses: documentation, commenting, variable mapping | `plc_program_outline / xref / visibility` (mapping), `snapshot / drift` (change management) | **B** below |
| Many protocols; OPC UA certificate setup breaks | 15 protocols (rungs vary — VERIFICATION-RECORD); `opcua_diagnose_connection` classifies cert/policy failures | demo it; no new work |
| Functional safety (IEC 61508/61511) demands review + traceability | Hash-chained audit, MOC, dry-run, enterprise signed evidence — but iaiops is **not** a safety tool | **C — done**: `safety: sis` refuses all writes; position traceability under 62443 / NIS2, never 61511 |

- **A — program ↔ field-point cross-reference** (MIT, analysis): join `plc_program_xref`
  / outline symbols and addresses with configured endpoint tags by **exact address
  match only** (never a name guess), plus live values. Report three lists: matched,
  in program but not configured, configured but unused by the program. Minimal
  version first; show it to engineers.
  **Minimal version shipped in 0.32.0**: `iaiops program xref-config` / MCP
  `plc_program_xref_config` — AWL/.scl × s7 and L5X × Logix only; every other pair
  is reported as not comparable, with no lists.
  **Follow-up shipped in 0.33.0 (#282):** Logix live reads compare
  the L5X controller name with the online name (not a unique device ID); S7
  AWL/SCL has no CPU identity, so an operator must attest export origin through
  the CLI before live reads.
  S7 STOP or unknown CPU state refuses point reads. AWL CALL parameter operands
  are labelled `reference` because their direction needs a block interface.
- **B — `iaiops program doc`** (MIT): deterministic I/O list + block outline +
  cross-reference + change history as one self-contained HTML. LLM optional and only
  to draft comments into a SEPARATE document — never written back into the project.
  **Minimal version shipped in 0.32.0**: `iaiops program doc --out x.html`, CLI-only,
  no LLM step yet.

## Status — 2026-08-22 (sequencing decided: OEE first, knowledge base second, PdM last)

`readiness` shipped (#166). The next question was no longer "what do we build" but
"in what order" — and a market check on 2026-08-22 changed the answer. Full
evidence with links: [MARKET-EVIDENCE.md](MARKET-EVIDENCE.md); the decisions it
produced: HLD §11–13 (D19–D27).

Three findings drove the ordering:

1. **The knowledge-base loop is already a shipping product category.** Aspen
   Mtell's own description is work orders → failure signatures → monitor for
   recurrence. So it is neither a moat nor an entry ticket — it is a **retention
   mechanism** (D20).
2. **PdM has a 60–70% pilot-stall rate**, and what stalls it is heterogeneity,
   not algorithms. It is the only capability needing BOTH history and labels, so
   it goes last (D19).
3. **OEE has a quantified, demonstrable pain**: manual Excel OEE overstates by
   **8–12 points**, because minor stoppages are too fast for a human to log. It
   needs no feedback loop to prove — just the tap.

And OEE turns out to have the **smallest semantic ask of any capability**:
`run/stop` + `count` + `cycle` — three tags. Downtime RCA needs a full tag list
plus an alarm source plus a historian. The §9 onboarding cliff is narrowest
exactly where the value lands first.

### ⚠️ The blocking finding: nothing collects continuously

An audit on 2026-08-22 found that OEE's *brain* is largely built —
`downtime_events()` segments stops from a state series, `six_big_losses()`,
`oee_multidim()` — while the thing that would feed it does not exist:

| | reality |
|---|---|
| `opcua monitor --duration-s 10` | a BOUNDED window, 10s by default |
| `metrics serve` | only READS the local store; never fills it |
| `~/.iaiops/data.db` | gains rows only when a human runs a read command |

**So "OEE first" is mostly about building continuous collection, not OEE maths.**
That brings disconnect buffering and backfill, retention, crash recovery and
start-on-boot — and it changes the product's shape from "a CLI you run" into
"a thing that runs".

### DONE — 1. Continuous collection (the actual first build)

- [x] **`iaiops collect plan` / `collect run`** — shipped. A BOUNDED assessment
      run (`--duration 7d`) that fills the local store, with a hard 14-day cap.
      There is deliberately **no run-forever mode**: that keeps the connectors'
      existing "never an unbounded loop" rule intact, and a run that states when
      it ends is a far smaller change-management ask than a resident daemon —
      which IS the deployment strategy (D21). `collect plan` contacts nothing.
- [x] **A gap is not a stoppage.** A failed read is never written as a value —
      not null, not a stale repeat — because either would be indistinguishable
      from a real sample downstream. Blind windows are reported as data, and the
      run states its coverage (66.67%, not "done"). Conflating the two would
      overstate losses, in the direction that flatters a vendor.
- [x] **The cross-protocol read is now public** (`core/collect/reader.py`). The
      dispatch already existed as `brain.monitor._read_point` over the capability
      registry's `monitor_read`; collection should not import a private name from
      the analysis layer. Collectable today: **opcua, modbus, s7, mc, eip,
      ethernetip** — 6 of 15 registered protocols.
- [x] **`readiness` now answers "can this endpoint be sampled at all"**, and OEE
      depends on it. Protocols without a point-read path are reported as a
      protocol property, not a configuration mistake.
- [x] **`fins` is collectable** — shipped. Omron is not a corner case in Asian
      plants, and it was absent purely because nothing mapped a single point
      reference onto the existing `fins_read_words` / `fins_read_bits`.
      **Collectable: 7 of 15** (opcua, modbus, s7, mc, eip, ethernetip, fins).
- [x] `parse_fins_ref` refuses rather than guesses. A FINS reference is
      area-qualified and the areas are different memory — `DM100` and `CIO100`
      hold different values in different places — so a bare `100` is refused with
      every area named. Assuming "probably DM" would return a plausible reading
      from the wrong place. Bits are checked against the area's bit code (`EM`
      has none) and against the 0-15 range.
- [x] **Retention** — shipped (`core/retain/`, `iaiops store status|prune`).
      Measured first: three tags at 200ms is **2.0 GB a week and 102 GB a year**,
      while the stop events derived from that same year come to about **3 MB**.
      A factor of ~35,000, and the whole design: **raw samples have a lifetime,
      derived facts do not**, so "what happened in March" stays answerable
      without keeping March's samples.
- [x] **You cannot prune data whose value has not been extracted.** A window is
      prunable only once SEALED (derived facts computed); the effective cutoff is
      the EARLIER of the policy and the seal. Without a seal watermark `--apply`
      refuses outright — deleting an unsummarized window destroys the only record
      of a period nobody has looked at.
- [x] **A pruned period refuses rather than estimates.** `raw_available_from()`
      says the raw data is gone and names the earliest that survives. Re-deriving
      from fragments would look like a measurement and could flatter: prune the
      samples covering a stoppage and availability goes UP.
- [x] **`prune --apply` is a governed WRITE** (`_cli_apply_param`), audited at
      `high` behind the approval gate. It touches no device but deletes history
      permanently, and there is no undo for samples that no longer exist. The
      write-classification contract was updated deliberately rather than
      silently — which is what that test is for (D10).
- [x] **`readiness` reports whether retention was DECIDED.** Optional, since a
      default applies — but continuous collection without a stated policy is a
      disk filling up on a schedule, and an unstated policy is a decision nobody
      made.
- [x] **Resume across interruptions** — shipped (`core/collect/session.py`,
      `collect run --resume`). The assessment run IS the deployment strategy
      (D21), and a week-long run that cannot survive a closed lid is not a
      week-long run.
- [x] **The time between stopping and resuming is a BLIND WINDOW**, exactly like
      a dropped connection. Stitching the halves into one continuous series would
      manufacture a measurement over a window nobody observed — and in the usual
      direction, since a stoppage that happened while we were away simply
      disappears and availability goes up.
- [x] **The deadline is the ORIGINAL end time**, never extended by a pause.
      "Collect for a week" means a week of the plant's operation, not a week of
      our uptime; pausing for twelve hours means six and a half days were
      covered. Extending the finish line until the sample count looked
      respectable would be measuring until the answer is convenient.
- [x] A resume reuses the ORIGINAL plan — resuming with a different interval
      would produce a series whose resolution changes half-way through.
- [x] Durations render at their own scale (`humanize_seconds`). Found by reading
      the resume output: twelve seconds of blind time printed as "0.0h", which is
      true and makes a real gap look like nothing.

- [x] **One connection per RUN, not per sample** — shipped, and found by
      pointing the collector at a real device. Per-call sessions are right for a
      CLI command reading one register, and wrong for continuous collection:
      measured at 500ms over two tags it opened **3.7 TCP connections a second**
      (~110 sockets in TIME_WAIT), which is **1.8 million** across the week-long
      assessment run. The client survives that; real Modbus devices commonly cap
      connections in the single digits and some exhaust their socket table under
      churn — so a week of reconnecting could take the line down while measuring
      how often the line goes down.
      **Verified on the real device: TIME_WAIT 110 → 0, ESTABLISHED → 1.**
      Additive via a new `session_read` capability: a protocol without one keeps
      the old behaviour rather than losing collection. `modbus` has it; the other
      six are the follow-up.
      ⚠️ The PLC-side risk is stated but UNTESTED here — a pymodbus server
      tolerates churn that a real PLC may not.
- [x] **`session_read` for all seven collectable protocols** — shipped. Nothing
      about connection churn is Modbus-specific: an OPC-UA server with a session
      limit, an S7 CPU with a PG connection budget and a Logix controller all
      have the same ceiling. A parametrized test asserts EVERY collectable
      protocol has one, so a protocol added later cannot join collection while
      silently keeping the churn.

### DONE — 2. OEE from configured tags

- [x] **A semantic role on `MonitorTag`** — shipped. `role:` takes one of
      `run_state` / `total_count` / `good_count` / `reject_count`; an unknown
      role fails the config rather than silently becoming "no role", and two tags
      claiming one role is refused (which is the production counter?). Roles are
      **declared, never guessed** (D16/D23).
- [x] **`run_state` requires `running_when`.** The trap this closes: `_is_running`
      treats any non-zero NUMBER as running, which is right for a coil and wrong
      for the status word most PLCs expose — `0=stopped 1=idle 2=running 3=fault`
      would count idle AND fault as productive, inflating Availability and OEE in
      the direction that flatters whoever sells the tool. One extra config line
      removes the whole class of error. `1` and `True` compare equal on purpose:
      a coil reads back as a bool while the author naturally writes `[1]`, and a
      strict match there would silently report zero run time.
- [x] **`ideal_cycle_time_s` on the endpoint** — a product SPEC, not something a
      machine reports, so it is a line value rather than a tag role. OPTIONAL:
      Availability is where minor stoppages live and needs only a run-state tag,
      so the headline gap is reachable before anyone looks up a spec. Without it
      OEE reports Availability (and Quality, given counts) and says so.
      ⚠️ One value per line is the simple case; a multi-product line needs one
      per product.
- [x] **`readiness` OEE went from `blocked` (inexpressible) to a real check.**
      A configured line now reports `degraded` — it can produce a number — rather
      than a dead end.
- [x] **`iaiops oee measure`** — shipped. Availability derived from collected
      history via the line's declared `run_state` tag, with `--reported` for the
      comparison. Pure math in `core/brain/oee_measure.py`; the CLI reads the
      store and renders (the `baseline` / `baseline_store` split).
- [x] **Three buckets, not two.** Time is running / stopped / **unknown**, and
      unknown is never folded into either. Availability is over KNOWN time, with
      coverage reported beside it; below 50% coverage no figure is reported at
      all, because a meaningless number that looks precise is the thing this
      product exists not to produce. Counting a blind window as downtime is the
      TEMPTING error — unexplained downtime inflates the losses a vendor can
      offer to fix.
- [x] **Minor stoppages counted separately** (≤300s default) — the ones a manual
      tally cannot record, and the usual source of the gap.
- [x] **The comparison cannot manufacture a favourable answer**: a refused
      measurement yields no gap, and a measurement ABOVE the reported figure is
      stated as plainly as one below. Hiding the second would make the first
      suspect.
- [x] **Performance and Quality** — shipped (`core/brain/oee_production.py`).
      Each factor is reported only when its inputs were DECLARED; a partial OEE
      that names what is missing beats a whole one with a guess inside it.
- [x] **A counter wrap must not become production.** A PLC counter goes up until
      it wraps or someone resets it, and both look identical in the samples
      (65000 → 3). `max - min` across a wrap credits ~65,000 phantom parts,
      sending Performance and OEE through the roof — flattering, and unquestioned
      because the counter really did read those values. So: sum the POSITIVE
      deltas and report the discontinuities. A wrap loses the partial increment
      before the rollover, **against us**, and nothing is invented either way.
- [x] Performance above 100% keeps its raw value and warns — faster than the
      design cycle means the cycle time or the count is wrong, and clamping
      silently would hide the bad input. `good > total` is refused rather than
      clamped, for the same reason: it means the wrong tag is in a role.
- [x] Verified against injected ground truth: Availability 83.5% (expected
      83.3), Performance 49.3% (expected 50), Quality 81.1% (expected 80), and
      the mid-run rollover reported as a discontinuity rather than 65,000 parts.
- [x] Wire `six_big_losses()` to the same derived inputs — `iaiops/core/brain/
      oee_losses.py`, reported by `oee measure`. It refuses without a declared
      good-count tag or ideal cycle: `good_count = total_count` is one line away
      and reports a PERFECT Quality factor, which reads exactly like a line with
      no rejects. "Planned time" is stated as OBSERVED known time, not the
      plant's schedule, which nobody has given us.
- [x] **`oee measure --report x.html`** — the figure a customer can be handed.
      `scan` and `compliance` could both write a file; the number this product
      most wants seen was the only one that could not be put on paper. One
      self-contained file (no external resource, no network request, no script
      tag), `--lang en|zh`. **Coverage precedes the figure and cannot be moved by
      configuration**, for the reason `discovery/report.py` gives about its own
      section order. The demo writes `oee-demo.html` with its honesty caveat
      rendered onto the page in the report's language.
- [x] Blind-window parts no longer inflate Performance. `count_production` summed
      every positive delta while availability excluded blind seconds from run
      time, so the ratio's two halves described different windows: **1.251 →
      0.995** across a 25s blind window, all upward. Found by running the demo,
      whose device is killed mid-run on purpose.

**Do not enter as "OEE software"** (D27) — Evocon, Fabrico, Symestic, TEEPTRAK,
MaintMaster and every MES are already there. The difference is the PATH to the
number: `scan` → `readiness` → confirm three tags → real OEE, with no added
hardware and no integrator visit. Those first two steps are already built and
nobody else has them.

### MOSTLY DONE — 3. The site knowledge base (retention, not entry)

> **Two** items remain, listed unticked below: human-declared line order and P&ID
> extraction. (Was three — reliability alongside confidence shipped in #193, and this
> blockquote contradicted the checklist 85 lines below it until 2026-08-25.) Formerly: reliability alongside confidence
> on the RCA verdict, human-declared line order, and P&ID extraction. Everything
> else shipped and was driven end to end against a real collected history
> (#172, #173, #180, #191).

Design in HLD §12. It must not gate the product's day-one value.

- [x] **The store and the provenance model** — shipped (`core/knowledge/`).
      One JSON file per site under the iaiops home, 0600, atomic temp+replace,
      never a device write — the `alias_store` conventions rather than a second
      scheme. Written human-readable (`ensure_ascii=False`, sorted keys) on
      purpose: this file is a tool's accumulated opinion about someone's
      factory, and if they cannot open it and see a relationship marked
      `suggested`, the guarantee exists only inside the process that wrote it.
- [x] **Every fact tagged `declared` / `derived` / `suggested`** (D23), and
      `suggested` is **withheld from reasoning** — withheld, not hidden:
      suggestions are the review queue. Promotion happens by a human confirming
      and by nothing else: no threshold, no accumulated agreement, no
      self-promotion after n sightings, each of which would be a way for the
      system to talk itself into believing its own guess. Confirmation records
      WHO and what the fact was BEFORE, so it can be reviewed or withdrawn.
- [x] **`derived` must show its evidence** — a derived fact nobody can check is
      a suggestion wearing a better label.
- [x] **Conflicts are reported, never averaged.** Higher trust supersedes lower;
      two `declared` facts that disagree raise, naming both values. Two humans
      contradicting each other is for a person to settle.
- [x] A site with no knowledge yet loads **empty rather than failing** — D20 in
      code: the product must work before the base has accumulated anything.
- [x] **Cases + the loop that closes** — shipped (`core/knowledge/cases.py`).
      `to_corpus()` produces exactly what `learn_cause_weights` consumes, so the
      corpus can finally be GROWN by use instead of only imported from a CMMS
      export. Verified by integration, not by shape.
- [x] **Labels from the audit trail** (D22) — `case_from_audit()` reads what
      someone actually DID after an incident: successful, high-risk actions only
      (a read is looking, a failed write changed nothing). Zero extra typing,
      because it already happened and was already recorded.
- [x] **An audit inference is NOT a label.** The action is a recorded fact; what
      it implies about the CAUSE is a guess, so it enters as `suggested` and
      waits for a person — composing with the provenance model rather than
      bypassing it.
- [x] **Anchoring is measured, and high agreement is a WARNING** (HLD §12.10).
      A person picking from our ranked list is a usable label but not an
      independent one; enough of those and the weights converge on whatever the
      tool already believed. Agreement is reported per capture mode, the
      anchored share is reported separately, and >90% agreement over ≥20 cases
      is flagged — on a real plant that more likely means the ranking is leading
      the expert than that it is that accurate. `to_corpus(include_anchored=
      False)` lets a site check whether its weights survive without them.
- [x] **The confirmation loop has an entrance** — shipped
      (`core/knowledge/case_store.py`, `iaiops case`). #173 built cases, capture
      modes and the corpus, but nothing could CREATE a case, so the loop had no
      way in. `case open` turns a stoppage into a case carrying what we ranked
      AND what someone did afterwards, straight from the audit trail at zero
      typing cost.
- [x] **One choice among the causes, never a text box.** `--cause` must be in
      `LEARNABLE_CAUSES`; anything else is refused with the vocabulary listed.
      Free text is why an imported CMMS corpus needs synonym mapping and still
      arrives full of "Fixed it" — a label captured here speaks the learner's own
      language, which is most of its advantage over a work order.
- [x] **The capture mode is DERIVED, never declared by the answerer**
      (`confirm_case` has no `capture` parameter). Whether an answer was anchored
      depends on whether we had already suggested it. Letting anyone mark their
      own answer "stated" would defeat the anchoring guard silently — the
      agreement rate would still look healthy while the weights drifted toward
      what the tool already believed.
- [x] **A dismissal is a label too, and free.** `iaiops case dismiss` costs one
      keystroke, never trains the weights, and leaves the pending queue.
- [x] `iaiops case agreement` surfaces the anchoring measurement, and the
      loop was verified end to end: 3 cases → 2 trainable → `learn_cause_weights`
      consumed them; 1 remained when anchored labels were excluded.
- [x] **Labels from the audit trail, not from data entry** (D22) — shipped
      (#173 + #191). `iaiops case open <endpoint>` opens a case per long stoppage
      and attaches the successful high-risk actions the audit trail already
      recorded. Verified end to end: a 27s stoppage detected from collected
      history came back carrying `then zw ran store_prune_cmd at 01:22:45`.
      `~/.iaiops/
      audit.db` already records what a human changed, when, and who approved it;
      `undo.db` holds the prior state. The fix an engineer applied through the
      tool right after a stoppage IS the label — captured at diagnosis time, in
      our own taxonomy, with the evidence attached. This matters because
      "operators will record the cause" is the single most documented failure
      mode in this category.
- [x] Human confirmation is **one choice among the ranked hypotheses**, never a
      free-text field — shipped. `iaiops case causes` lists the seven the learner
      speaks; `case confirm --cause` takes one of them; `case dismiss` records a
      negative label for one keystroke.
- [x] **Reliability alongside confidence** (D24) — shipped. Every verdict carries
      `reliability`: whether the shipped defaults or a site profile is in use and,
      when known, how many confirmed incidents shaped it. A thin history says how
      thin ("2 confirmed incident(s) so far — below the learner's floor"), and a
      bare weight map admits its basis is unknown rather than staying silent,
      which would read as "learned from a lot". Getting there fixed a second
      thing: `diag learn-weights` output could not be fed to `diag rca --weights`
      despite that option's help text saying to do exactly that.
- [x] **Self-confirmation guard** (D25 neighbourhood, HLD §12.10) — shipped. The
      capture mode is DERIVED from whether the cause was one we ranked, never
      declared by the answerer; `iaiops case agreement` reports agreement and
      anchored share separately, and warns above 90%. `diag learn-weights
      --independent-only` trains on labels our ranking did not shape, so a site
      can see whether its weights survive without them.
- [ ] Relationships: human-declared line order first. Timestamp co-occurrence
      produces **candidates for confirmation only**, never edges (D25).
- [ ] Line-design/P&ID extraction belongs to the agent front-end and produces a
      PROPOSAL a human confirms (D26) — so the knowledge base never depends on a
      model and the offline app loses nothing.

### Open — 4. PdM (last, and deliberately so)

Needs both accumulated history and labels. Everything above is its prerequisite.

### Open — onboarding (reframed)

`onboard` is not a wizard — it is **the knowledge base's first write**. Doing it
before there is somewhere to put a confirmed mapping would produce a wizard whose
output has nowhere to go, which is why it now follows rather than leads.

---

## Status — 2026-08-19 (unreleased: site discovery + the onboarding gap it exposed)

Two things landed that the earlier status blocks could not have named, because the
first of them did not exist yet.

**Site discovery shipped** (#161 engine, #162 CLI). `iaiops scan` answers the question
that comes *before* every other capability in this product — "what is on this network"
— with no writes, a fixed industrial port allowlist, a zero-emission dry run, and a
self-contained HTML report whose first section is what it touched. Verified through the
command against a real Modbus device.

**Building it exposed a larger gap than it closed.** Every capability before `scan`
assumed you already knew your endpoints; `scan` removes that assumption for the
*device* layer and, in doing so, makes it obvious that nothing removes it for the
*semantic* layer. A new user can now discover 40 devices in an afternoon and still have
no idea which of them matters, which tag is the production counter, or which of the
eleven flagship scenarios they are actually able to run today.

That is not a documentation problem. **"Readiness" was never a first-class concept in
this architecture** — it is now written down as `docs/HLD.md §9`, and the work below is
the part that is still missing.

### Open — onboarding (SUPERSEDED by the 2026-08-22 sequencing above — kept for its detail)

- [x] **`iaiops readiness`** — shipped. A command answering "what can I run right now, and what
      is each blocked capability missing". Doubles as a **maturity baseline**: re-run
      after every site change, and use it to tell a customer what they must invest to
      unlock which scenarios. Report-only: it must NEVER guess a semantic mapping
      (HLD §9.4/D16 — a wrong production-counter mapping produces plausible-looking OEE
      numbers, which is worse than an error).

      Building it surfaced a prerequisite that is not merely unset but
      **inexpressible**: `oee_compute` takes five plain numbers and `MonitorTag`
      carries only a ref, a label and thresholds — there is no field saying "this
      tag is the production counter". The report says so rather than "not
      configured", because the latter sends someone hunting for a setting that
      does not exist. **Adding a semantic role to `MonitorTag` is the unlock for
      OEE-from-configured-tags** and is now the concrete next step.
- [x] **`iaiops onboard`** — chain the pieces that already exist: `scan` → config draft
      → per-device point-list browse (`opcua/discovery.py`, `eip_list_tags`, Modbus
      templates) → ~~heuristic semantic guess **presented for human confirmation**~~ →
      readiness report. **Closed 2026-09-05.** `onboard status` reports which of the six
      steps a site is on and names the ONE command that advances it, derived from the
      store and `config.yaml` every time (no state file to go stale). `onboard draft`
      turns a stored scan into `config.yaml` endpoints — connection facts only, each
      naming the observation that justifies it, each unestablished field emitted as a
      comment saying what it is waiting for. For this the scan candidate now records
      **which port** it was confirmed on, which it previously knew and discarded.

      Be precise about the point-list step: `onboard` **routes to** the browse command
      for that endpoint's protocol (`opcua browse`, `eip tags`, `modbus templates`,
      `bacnet objects`, `mqtt browse`, `ethercat slaves`, `hart dynamic`,
      `mtconnect probe`, `iolink ports`) — it does not ingest their output into
      `config.yaml`. Adding points stays a person's edit, for the same reason
      `tags apply` emits a patch instead of writing one. Where a protocol genuinely
      has nothing to ask (S7/MELSEC/Omron expose no symbol table on the wire) it says
      so in that protocol's terms and names where the addresses do come from.

      **The heuristic semantic guess was deliberately NOT built**, and the strikethrough
      is the decision, not an omission. `tags export` already refuses to pre-fill `role`
      next to a tag called `GoodPartsCounter` (D16): a wrong production counter yields a
      plausible OEE, which is worse than an error. A guess "presented for confirmation"
      is the same guess — confirmation dialogs get accepted — and it would sit in the
      one artefact that gets pasted once and trusted for years. So `onboard draft` emits
      `tags: []` and hands the semantic step to `tags export|apply`, where a named person
      confirms it. Reconsider only with evidence that a suggestion column changes what
      people actually declare; the observation ("the name matched a pattern") and the
      conclusion ("this counts production") would have to stay visibly separate.
- [ ] **Both front-ends, one engine** (D17). CLI for engineers on an edge box with no
      GUI and for CI; an App page for the field, because confirming a hundred-row point
      list is a table interaction, not a command-line questionnaire. The engine returns
      structured results; each front-end only renders. CLI covers the point-list step
      with export-CSV → edit → import rather than interactive row-by-row prompting.

### Open — analysis depth (still valid; slots after collection + OEE)

The three flagship directions are **conservative baseline alerting, complete downtime
RCA, and OEE**. Their shared bottleneck is readiness, not algorithms — so this block is
deliberately sequenced *after* the one above. Two are real gaps rather than polish
(HLD §10.3):

- [x] **Contextual baselines.** — shipped 0.27 (`baseline_learn_contextual` /
      `baseline_check_in_context`). Context is DECLARED, a thin context refuses to
      learn rather than borrowing another's samples, and a reading in an unlearned
      context is `unknown_context` — never compared against the global band, because
      that renders "never seen this regime" as "this regime is normal".
      Original note: `learn_baseline` produces ONE robust band per tag,
      segmented only at the latest operator change. OT normal ranges move with context
      — shift, product/recipe, start-up vs steady state — so one band is either too
      wide to catch a real excursion or too mixed to learn at all. Learn per bucket and
      locate the current context before comparing. Keep the refusal discipline: a
      bucket without enough samples **refuses to learn** rather than falling back to a
      global band, which would disguise "never seen this regime" as "this regime is
      normal".
- [x] **结论分级与假设账本**（D28-D30，HLD §10.3④）— shipped. Four grades
      (`candidate`/`probable`/`confirmed`/`excluded`); every hypothesis carries
      counter-evidence, gaps and one next step; a cause supported only by
      post-onset signals is excluded with its reason and can never be primary;
      `confirmed` is reachable only from outside the ranking, wired to the case
      loop via `diag rca --from-case`. Borrowed from an IT-side log-analysis
      platform's method — specifically **the parts of it that need no model**.
- [x] **Relationship-aware correlation** (D18) — shipped 0.27 as `downtime_attribution`.
      Direction from declared line order, order from timestamps, BOTH required; assets
      the topology does not connect stay unattributed; no relations ⇒ `not_evaluable`,
      never inferred from co-occurrence.
      Original note: `_proximity_scale` weights evidence by
      TIME only (cause precedes effect). Without an upstream/downstream axis, one
      upstream stoppage yields a run of equally-confident downstream false root causes.
      Sources ranked by trust: a human-declared line order (enough to start) → SNMP/LLDP
      adjacency (network layer, not process layer) → co-occurrence inference (weakest,
      and readily mistakes correlation for causality).
      **Now also the second exclusion axis**: with a declared line order, a
      downstream false root cause is not merely down-weighted but `excluded` with
      a reason, reusing the grading that shipped above (HLD §10.3④).
- [x] Event-type clustering for alarms — shipped 0.27 as `alarm_event_clusters`.
      Exact equality of a normalized message (case / punctuation / digits removed), not
      similarity; every cluster lists the wordings and sources it merged.
      Original note: `alarm_bad_actors` groups by source, so ten
      phrasings of one fault count as ten bad actors. Incremental; lowest of the three.
- [x] **Prerequisites belong in the sales deck.** `ppt/industrial-aiops-介绍-v1.pptx`
      slides 9–20 use a 如何做 → 得到什么 → 价值 → 意义 frame with no 前置条件 row.
      Three of the four evidence classes behind the flagship RCA story need a human or
      a configured historian (HLD §9.2); a demo that omits that will fail on first
      contact with a real site.
      **Closed 2026-09-02.** The OEE report carried the row first; the decks now
      carry it too. Every scenario band in the Chinese (国内版 / 国际版) and English
      decks has a 前置条件 / "Needs first" block beside its 痛点, naming what has to
      exist before that scenario runs — a configured endpoint, a declared
      production-count tag, an exported program file, an integrated historian.
      The RCA one says outright that three of its four evidence classes need a
      person or a configured historian.

### Also now guarded rather than merely claimed

- **The analysis layers cannot reach a language model.** `core/brain`,
  `core/discovery`, `core/runtime` and `connectors` are AST-scanned for any import
  route to a model (`tests/test_brain_is_llm_free.py`, 136 files). This makes
  "the edge app loses nothing without an LLM" a structural property instead of a
  current-state observation — and it is the reason a pure-app front-end and an agent
  front-end are the same engine, not two products.

## Status — 2026-08-02 (historical; current release is `iaiops 0.32.0`)

Latest published: base **`iaiops 0.21.1`**, energy **`iaiops-energy 0.1.11`** — PyPI +
GitHub Release (with the signed Margo package) + MCP registry + SkillHub ×10 + 5 signed
profile images. Energy carries no unreleased commits; its `iaiops>=0.20.3` pin picks up
the current base on a fresh install. Glama needs no per-release step: both repos are
listed and the page re-renders the GitHub README on its own schedule (re-checked
2026-10-13: the listing showed 0.28.0 with nothing submitted).

Since the 2026-07-19 block below: **0.18–0.20.x** (audit on both front-ends via a central
`_govern.py`, effect-based write risk, MCP tool annotations derived from
`@governed_tool`, the NATS 120s hang, `bacnet_write_property`'s unverified `applied`),
then a **verification sweep** across 0.21.0/0.21.1 that cleared every open item on
`docs/VERIFICATION-RECORD.md`'s register and cost **eight product fixes** — among them an
IoTDB reader that returned one tag's values under another tag's name, a TDengine
coverage query that could never have run, an `opcua_diagnose_connection` that leaked a
thread and hung the process, and an RCA pre-incident window that kept each tag's oldest
samples and reported them as complete.

**The statement below that "nothing non-hardware-gated is currently open" was wrong when
it was written, and the sweep is how that was found.** Feature development being
complete is not the same as the features being verified: five protocols and both MCP
transports had never met a real counterparty, and every defect above was invisible to a
green unit suite because the mocks had been written to match the code. The current open
list lives in `docs/VERIFICATION-RECORD.md` — it is short, and it is the honest one.

Still true, and now with more behind it: the remaining value is in **real-device**
verification (rung 3 is zero everywhere, see
`docs/VERIFICATION-RECORD.md`, which grades it per protocol) and
ecosystem conformance. Everything that does NOT need hardware is reproducible on a
developer machine — see the container recipes in `VERIFICATION-RECORD.md`.

## Status — 2026-07-19 (historical: `iaiops 0.17.0` · `iaiops-energy 0.1.7`)

Latest published: base **`iaiops 0.17.0`**, energy **`iaiops-energy 0.1.7`** — PyPI +
GitHub Release + MCP registry + SkillHub + 5 signed profile images. Since the 2026-07-13
block below: **0.15.0** (CC-Link tools over master-PLC SLMP, CMMS corpus bridge, timed
A&C, air-gap packaging, signed artifacts), **0.16.0** (eight depth features at zero
tool-surface growth: EtherNet/IP PCCC, MTConnect long-poll streaming, PdM RUL, OEE Six
Big Losses, Sparkplug DataSet/Template, live-verified OPC-UA cert security, RCA causal
graph, ISA-18.2 alarm rationalization), and **0.17.0** (weak/local-model hardening — the
`IAIOPS_NO_EGRESS` registration gate and the return envelope; the `IAIOPS_READ_ONLY` gate
also shipped here but was **removed** in a later release — read/write authorisation is the
caller's decision, and the tap's guarantee is un-bypassable audit on both MCP and CLI; see
CHANGELOG and `docs/HLD.md`).

MCP-registry publishing is now automated from CI via OIDC in both repos
(`.github/workflows/publish-mcp.yml`); the manual `mcp-publisher login` path cannot work
for this org (third-party OAuth app restriction) and its token lived five minutes, which
is why the registry step was skipped in several past releases.

Both items that were open here on 2026-07-19 are now closed:
- ✅ **`iaiops-enterprise`** — both posture gates wired into its own `FastMCP` server and
  the return envelope adopted for `evidence_export`; shipped as `iaiops-enterprise` 0.3.0
  (read-only there now goes 9 → 7). Private wheel, no PyPI.
- ✅ **Doc drift** — the two stacked validation blocks in `README.md` are folded into one,
  anchored at v0.18.0 and grouped by strength of verification.

**Nothing non-hardware-gated is currently open.** Feature development is effectively
complete; the remaining value is in real-device verification and ecosystem conformance,
and both need a field partner rather than more code — see the README's
*Beta testing & co-creation* section for how to reach us. The hardware-gated
待核实 list below is unchanged.

## Status — 2026-07-13 (historical: `iaiops 0.14.0` · `iaiops-energy 0.1.5`)

Latest published: base **`iaiops 0.14.0`**, energy **`iaiops-energy 0.1.5`** (PyPI +
GitHub Release + MCP registry). Since the 2026-07-02 block below was written, five
more base releases shipped (0.9.0–0.13.0: FINS / IO-Link / BAS / Ignition read
layers, warehouse / clinical / renewables / plcnext editions, adapter belt, fleet
rollup, PdM + downtime triage, menu-mandatory MCP selection), and IEC-104 gained a
genuine c104 loopback round-trip in `iaiops-energy` (2026-07-13,
`tests/test_iec104_live.py`). The hardware-gated 待核实 list below is unchanged.

## Status — 2026-07-02 (historical; what was actually left then)

Feature development is essentially **complete and published** (base `iaiops 0.8.0`,
energy `iaiops-energy 0.1.2` — PyPI + GitHub Release + MCP registry). Read paths for
Modbus-RTU / BACnet / DNP3 / IEC-61850 are **live-verified** (container simulators;
each found + fixed real connector bugs). What genuinely remains is NOT feature work:

- **Hardware-in-the-loop verification** (needs physical gear, can't be coded): EtherCAT
  (no software simulator — hardware-only), physical RS-485 (Modbus-RTU), live HVAC
  (BACnet write/COV/trend), live HART-IP gateway, live RTU/IED, live PLCnext.
- **信创 hardware**: 国产 OS (麒麟/统信) · 芯 (鲲鹏/海光) · PLC (汇川/台达/信捷) on-target passes.
- **Out of scope (won't do)**: CC-Link *network participation* (but the master-PLC SLMP read
  route is feasible with zero hardware — study: `docs/CCLINK.md`) / PROFIBUS-DP / FL-net;
  IEC-61850 GOOSE/SV; PROFINET RT cyclic.
- **Optional depth**: ~~DNP3 master link-layer status~~ ✅ (energy repo: IMasterApplication
  keep-alive + IIN wired, surfaced by `dnp3_link_status.link_layer`; live 待核实); ~~HART true
  unsolicited burst subscription~~ ✅ (`hart_burst_listen` passive publish listener beside the
  active `hart_burst_sample`; live gateway 待核实); ~~SIEM forwarder auth header~~ ✅ (configurable
  scheme/header env: `IAIOPS_FORWARD_AUTH_SCHEME`/`_HEADER` for Splunk HEC / Elastic ApiKey /
  X-Api-Key). Remaining: OPC-UA FX/TSN (2026 cert watch).

Everything below is the detailed backlog with per-item status.

## Editions / connectors (new verticals)
- 📦 **energy edition — split out to [`iaiops-energy`](https://github.com/industrial-aiops/industrial-aiops-energy)**
  (`pip install iaiops-energy`; depends on `iaiops` core). Removed from this repo; see
  `docs/ENERGY-SPINOUT.md`. History below is retained for context.
- ✅ **energy edition** — shipped in v0.6.0 (read-only monitoring): IEC 60870-5-104
  (`c104`), DNP3 (`pydnp3`), IEC 61850 MMS (`pyiec61850`), with the `energy` MCP
  profile + `iaiops[energy]` bundle. **Binding verification pass (2026-06-30):**
  IEC-104 c104 **symbol/surface pass 2026-06-30** (`tests/test_binding_contracts.py`
  exercises the actual `iec104_session`); a **genuine loopback round-trip first
  passed 2026-07-13** in `iaiops-energy` (`tests/test_iec104_live.py`) — the earlier
  "real c104 loopback" wording here was an overclaim (see
  `docs/PREVIEW-VERIFICATION.md`); IEC-61850 **pin corrected** — the extra
  pointed at the unrelated PyPI `iec61850` (async OOP client, 0 driver symbols); it
  now pins `pyiec61850` (libiec61850 SWIG) and all 14 driver symbols are verified
  present. **Still 待核实:** DNP3 (`pydnp3` ships no wheel + needs a live outstation;
  not yet CI-verifiable) and live-RTU/IED reads. Follow-ups: DNP3 `is_online` live
  link-state via OnStateChange; live-device pass; IEC-61850 GOOSE/SV (out of scope).
  - ✅ **独立仓 spin-out DONE** (internal HLD §3 D4 / §10 P6): moved to the standalone
    [`iaiops-energy`](https://github.com/industrial-aiops/industrial-aiops-energy) repo
    (published **0.1.2** — PyPI + MCP registry), depending on `iaiops` core. DNP3 +
    IEC-61850 monitor paths were then **live-verified** in that repo. See
    `docs/ENERGY-SPINOUT.md`.
- ✅ **building edition** — shipped in v0.6.0 (read-only): BACnet/IP via `BAC0`
  (discover / object-list / read-property / read-points), `building` MCP profile +
  `iaiops[building]` bundle. **Verified 2026-06-30:** fixed a fabricated `whois()`
  call → BAC0's real `who_is()`; who_is/read/disconnect surface verified present
  (contract test guards it). **Read path verified live 2026-07-02:** a genuine Who-Is
  discover + present-value read round-trip against a real bacpypes3 virtual BACnet/IP
  device on a two-IP subnet in a Linux container (`tests/test_bacnet_live.py`) — this
  also caught + fixed that modern BAC0 (2024+) is async-first (bridged onto a dedicated
  loop, `iaiops/core/runtime/bacnet_async.py`) and that `_norm_device`/`_norm_object`
  must parse bacpypes3's real `IAmRequest` + kebab-case object types. 待核实: live
  building/HVAC read on physical gear (write/COV/trend). **Unreleased:** added
  bounded COV subscriptions (`bacnet_cov_subscribe` — count+timeout capped, always
  unsubscribes) and read-only trend-log reads (`bacnet_read_trend_log` via
  `readRange`); BAC0 `cov`/`cancel_cov`/`readRange` surface contract-verified, live
  COV/trend behaviour still 待核实 (no gear). ✅ present-value write shipped behind the
  MOC gate (`bacnet_write_property`, priority/relinquish, HIGH / dry-run / undo).
- ✅ **process edition — HART-IP connector** — shipped (read-only): `hart_device_identity`
  / `hart_primary_variable` / `hart_dynamic_variables` over HART-IP (UDP/TCP 5094) via the
  `hart` extra (`hart-protocol`), added to the `process` profile/bundle. The HART command
  codec is verified against the real library; live-gateway behaviour stays **待核实**
  (not validated against a live HART-IP server/gateway). Write/device-specific commands
  not exposed.
  - ✅ **TCP transport** — `transport: tcp` selects a stream session (`HartIpTcpSession`)
    alongside the UDP default; reuses the 8-byte framing and **length-delimits** the
    stream by the header `byte_count`. Loopback-verified against an in-process HART-IP
    TCP server (real ACK → real ops/codec). ✅ burst-mode sampling shipped
    (`hart_burst_sample`); live-gateway validation still 待核实; a true unsolicited
    burst subscription stays optional.
- ✅ **PROFINET (read-only)** — shipped in v0.6.0: DCP discovery / identify / asset
  via `pnio-dcp` (`profinet_discover` / `profinet_identify_station` /
  `profinet_station_params` / `profinet_asset_inventory`). No RT cyclic data; DCP
  *Set* — ✅ `profinet_dcp_set` (set-name / set-ip) shipped behind the MOC write gate
  (HIGH risk, `dry_run` default True, undo captures the prior name/ip).
- ✅ **Modbus-RTU (serial)** — shipped: the Modbus connector now selects pymodbus's
  `ModbusSerialClient` when an endpoint sets `transport: rtu` (or a `serial_port:`),
  with `baudrate`/`parity`/`stopbits`/`bytesize` config; the same read ops work over
  RTU and TCP. ✅ **live-serial round-trip VERIFIED 2026-07-02** (socat PTY pair +
  pymodbus RTU server in a container, `tests/test_modbus_rtu_live.py`); a physical
  RS-485/USB device is the only remaining step.
- ✅ **Phoenix Contact PLCnext vPLC (虚拟化 PLC) — route-verified** (no new connector):
  PLCnext exposes its process data over a built-in OPC-UA server (opc.tcp 4840) and a
  Modbus-TCP server, both of which the existing `opcua` + `modbus` connectors already
  speak — no new driver. For convenience it now has a dedicated **`plcnext` MCP profile**
  (`IAIOPS_MCP=plcnext` → opcua+modbus, with an `iaiops-mcp-plcnext` shim), an
  **`iaiops[plcnext]`** pip extra, and a **`phoenix_plcnext_process_be` Modbus register
  template** (documented default GDS/process block, `待核实` per project mapping).
  `tests/test_plcnext_route.py` pins both routes: the OPC-UA path against a **real
  in-process asyncua server** reproducing the `Arp.Plc.Eclr` GDS address space
  (reachability + GDS tag discovery + value read), the Modbus path against a faked
  PLCnext process-data holding block (float32 + status word decode), plus the profile
  resolution and the register template decode. Coverage is declared in
  `iaiops/core/brain/overview.py` (`protocols_supported`). **待核实:** reads against a
  live/physical PLCnext (no gear in CI). Follow-ups: 汇川/台达/信捷 domestic-PLC live pass
  (same reused-Modbus/Ethernet pattern); GDS security (sign/encrypt) once demanded.
- ❌ Not doing: CC-Link *network roles* (master/slave/device stacks — hardware/cert-gated,
  write-side). ✅ **Shipped instead** (2026-07-15, study + Phase 1 in `docs/CCLINK.md`):
  CC-Link link-device + SB/SW network-diagnostics reads *through the master PLC* via SLMP
  (= MC 3E frame; the existing `mc` connector) — `mc_cclink_templates` /
  `mc_cclink_link_read` / `mc_cclink_network_health` (classic SW0080–; IE Field SB0049 +
  SW00B0– + SW00A0– baton pass; mock-tested, live pass `待核实`). Still not doing:
  PROFIBUS-DP (needs a master card, not software-tappable), FL-net (niche, no library).

## UNS / MQTT as a data SOURCE (2026-09-12)

- [x] **Make MQTT/Sparkplug collectable.** **Closed 2026-09-12** — shipped on main;
      the tap refuses stale and orphaned points, verified across three hosts against
      a real broker and a spec-correct edge node. **待核实:** that edge node is our own,
      written to the Sparkplug spec — not a commercial edge node or broker product, so
      this is not a third-party pass. As the problem stood before that,
      `can_collect("mqtt")` was **False** —
      `read_ref`, `monitor_read` and `session_read` are all `UNSUPPORTED` in the
      capability registry. So for a plant whose data has already been unified into
      MQTT/UNS — the direction the whole industry is moving, and the one a 2026-09
      field deck from automotive Japan describes — **iaiops has no tap at all**. We can
      browse the topic tree, decode Sparkplug, audit the namespace and diff its schema,
      and still not read a single point or collect one hour of history.

      The design constraint is the whole feature, and it is the one this repo keeps
      re-learning: **MQTT is push.** A last-value cache returns the last value forever
      after the publisher dies, so availability reads 100% on a line that stopped —
      the flattering error in its purest form, and the same shape as the MTConnect
      `Agent` device reporting AVAILABLE whenever the agent answers (#220 era). So:

      * a stale point must become a **gap**, never a repeated reading — the collector
        already has the blind-time concept from `oee measure`;
      * Sparkplug NDEATH/DDEATH and STATE are a **liveness signal we already decode**
        (`sparkplug_node_list` tracks online/born/death) — a dead node's metrics are
        not readings, cache or no cache;
      * **plain MQTT has no death signal at all.** Only staleness is available there,
        and the product must say which of the two guarantees a given endpoint gets
        rather than letting the stronger one be assumed.

      Hook: `session_read` (read from an already-open client) is exactly the seam —
      `mqtt_session` already builds/connects/closes a client, it just never subscribes.
      `can_collect` keys off `monitor_read`, so that one needs an honest answer too
      (a bounded subscribe-and-wait; retained messages return immediately, and a
      non-retained topic must report that it waited and saw nothing rather than
      returning stale).

- [x] **`onboard` knows the two journeys.** **Closed 2026-09-12.** A UNS site was
      sent to `scan run` first, and a scan never identifies MQTT. `onboard status` now
      derives `devices` vs `uns` from config.yaml, asks when it cannot, and forks
      `uns` into B1/B2 from a stored `uns-live-audit` verdict. The point-list draft
      now follows the collectable MQTT tap; it proposes refs from observed BIRTHs.

- [x] **Sparkplug BIRTH → point-list draft (merged to `main` in #283;
      unreleased).** `mqtt point-draft`
      turns a bounded `live-schema` capture into unconfirmed refs with empty roles;
      it does not edit config or claim the capture is complete. Operators add chosen
      refs to config.yaml, then use `tags export/apply` to confirm semantics.
      **`role` stays empty (D16).**

**Boundary note.** All of the above is MIT and stays MIT: §8.3 rule 1 (it lets the tap
read a data point it could not read before), and §8.3 names "任何协议 connector" among the
things that may never move to enterprise. The *attested* form — "this site's namespace,
over this window, with who confirmed what, signed" — is `iaiops-enterprise` E8.

## Capabilities / intelligence
- ✅ **AI downtime root-cause copilot (flagship)** — shipped in v0.5.0 as
  `downtime_root_cause` (`iaiops/core/brain/rca.py` + MCP tool + `iaiops diag rca`):
  temporal cross-protocol correlation (cause-before-effect), noisy-OR confidence,
  evidence-cited verdict, advisory human-approved/undoable action, anti-hallucination
  (`insufficient_evidence` over guessing). ✅ Live evidence auto-collection shipped
  too (`downtime_root_cause_live` / `iaiops diag rca-live`): gathers
  diagnose_dataflow + per-ref sampled series (→ tag_health) + active OPC-UA
  conditions for the window instead of requiring injection. ✅ **Learned /
  configurable per-site cause weights** shipped (Unreleased): `downtime_rca`
  takes a clamped `cause_weights` `{cause: multiplier}` override (neutral 1.0 =
  default), and `iaiops/core/brain/rca_weights.py` (`learn_cause_weights`, MCP
  tool + `iaiops diag learn-weights` / `iaiops diag rca --weights`) derives that
  per-site profile from a labeled incident corpus via an explainable smoothed
  signal→cause precision estimator (Laplace smoothing + per-cause min-sample
  guard + thin-history fall-back to defaults). ~~Maintenance-log corpus link~~ ✅
  (2026-07-15, Unreleased): `iaiops/core/brain/maintenance_log.py` +
  `rca_corpus_from_maintenance` MCP tool + `iaiops diag corpus` (CSV/JSON CMMS
  export → `[{cause, signals}]` corpus → weights) — explicit cause → EN/中文
  synonym table → unambiguous keyword inference; ambiguous/unknown rows are
  reported, never guessed. ~~Timestamped alarms from a live A&C event source~~ ✅
  (2026-07-15, Unreleased): `opcua_alarm_events` (bounded A&C event subscription +
  ConditionRefresh; events carry the server's own Time) — `collect_evidence` /
  `downtime_rca_live` now try the timed path first and fall back to the untimed
  address-space scan; verified against a real in-process asyncua server
  (third-party A&C servers `待核实`).
- ✅ **Data-quality watchdog enhancements** — shipped: configurable staleness/gap
  per tag + per feed (`staleness_s` / `gap_threshold_s` / `flatline_after_s`),
  flatline + dead-heartbeat surfaced as a first-class scored `liveness` section, and
  a cross-endpoint **fleet rollup** (`data_quality_fleet_rollup` brain fn + MCP tool +
  `iaiops diag dataquality-fleet`) that ranks endpoints by their worst tag and
  aggregates bad-quality counts across endpoints (extends `_rollup_endpoint`).
- ✅ **Modbus byte-order auto-detect + vendor register templates** (R4 community pain) —
  shipped: `modbus_detect_byte_order` (pure decode: scores all candidate word/byte
  orders for a numeric type against a hint/range) + `modbus_list_templates` /
  `modbus_apply_template` (curated vendor register maps → named tags). New
  `iaiops/connectors/modbus/byteorder.py` + `templates.py`, fully unit-tested.
- ✅ **UNS governance** — shipped in v0.6.0: `uns_topic_audit` (naming conformance +
  topic-sprawl: casing collisions / scattered leaves / depth outliers) + `uns_schema_drift`
  (Sparkplug NBIRTH baseline-vs-current → none/additive/breaking). Governable neutral
  source, not a broker. ✅ Follow-up shipped: **live MQTT/Sparkplug subscription** —
  `uns_live_audit` / `sparkplug_live_schema` / `uns_live_drift`
  (`iaiops/connectors/sparkplug/live.py` + `iaiops mqtt uns-live-audit` / `live-schema`
  / `uns-live-drift`) capture topics/BIRTHs from a live broker over a bounded window
  (msg-cap AND timeout) and feed the existing analyzers — closing the loop. Live-broker
  end-to-end path 待核实 (validated vs eclipse-mosquitto locally; no broker in CI).
- ✅ **Tag auto-discovery + semantic modeling + safe alias layer** — shipped:
  `opcua_discover_tags` (`iaiops/connectors/opcua/discovery.py` + `iaiops opcua
  discover`) walks the OPC-UA address space, collects Variable nodes enriched with
  datatype / value / engineering-unit / a heuristic semantic class, groups them into
  assets by browse path, and proposes a clean canonical alias per tag with a
  naming-quality report (alias collisions / cryptic names). Advisory only — no
  server-side rename. Skips ns=0 infrastructure by default. Verified against a real
  asyncua server. Follow-ups: ~~extend the classifier (more domains)~~ ✅ (humidity /
  conductivity / pH / turbidity / density added); ~~cross-protocol model (Modbus register
  maps → same alias layer)~~ ✅; ~~persist/diff the adopted alias map over time~~ ✅
  (`alias_store.py` + `adopt_alias_map` / `diff_alias_map`).
- ✅ **Cross-protocol semantic / asset / alias layer** (the follow-up above) —
  `cross_protocol_asset_model` (`iaiops/core/brain/asset_model.py` + `iaiops analytics
  asset-model`) fuses per-protocol tag feeds (OPC-UA discovery + Modbus register
  templates) into ONE asset/tag model: tags are re-classified with the SAME shared
  classifier (lifted to `iaiops/core/brain/semantics.py`, re-exported by
  `opcua/discovery`), grouped into assets ACROSS protocols, given a canonical
  `<site>.<asset>.<class_or_name>` alias, and checked for alias collisions,
  same-physical-quantity-on-two-protocols overlaps, and cryptic names. Pure +
  advisory (no server-side rename). Follow-ups: persist/diff the adopted alias map;
  add more per-protocol feed adapters as connectors gain tag discovery.

## China / 信创 (market entry for fabs like 华星)
> v0.6.0 shipped the documentation + code artifacts; the **hardware validation**
> rows remain 待核实. See `docs/CHINA.md`.
- ✅ **Offline / air-gapped install** — documented (local wheelhouse, `pip install
  --no-index`); pure-Python core + per-protocol extras make it work without a
  public index. (docs/CHINA.md §2.)
- ✅ **National time-series DB integration** — `historian_push` sink for TDengine
  (`iaiops[tdengine]`) + IoTDB (`iaiops[iotdb]`); no own store, no InfluxDB bind.
  **Live-verified 2026-06-30** against containerized servers (write→read round-trip):
  IoTDB via the real `IoTDBSink`; TDengine after fixing a real bug — the `value`
  column is a TDengine reserved word and must be back-quoted in the `CREATE STABLE`
  DDL (mock tests never hit the live parser).
- ⏳ **国产 OS / 芯 validation** — 麒麟/统信, 鲲鹏/海光: validation matrix documented
  (docs/CHINA.md §3), **待核实** (not hardware-verified). Per-protocol extras make
  overseas deps replaceable.
- ⏳ **国产 PLC validation** — 汇川 / 台达 / 信捷 over the existing Modbus/S7 paths;
  documented, **待核实**.
- ✅ **Compliance mapping table** — `compliance_mapping` tool + `iaiops compliance`
  CLI: 《工控系统网络安全防护指南》(分区隔离 / 可审计 / 双向认证 / 最小权限 / 数据保护 /
  自主可控) with honest per-control status + gaps.
- ✅ **Compliance mapping expansion (等保 2.0 / IEC 62443)** — each control now carries a
  `crosswalk` to the matching 等保 2.0 (GB/T 22239-2019) control class and IEC 62443
  foundational requirement (FR1–FR6); surfaced by a new `compliance_frameworks` MCP tool
  (governed, read-only) and `docs/CHINA.md §5.1`. Onboarding/audit reference, not a
  certification. ✅ per-level (等保 二级/三级) control deltas shipped
  (`compliance_dengbao_levels` MCP tool + `iaiops compliance --dengbao-level`).

## Security / governance (shipped 0.8.0)
- ✅ **双向认证 mTLS** — OPC-UA certificate security mode (`set_security_string`
  policy/mode + client cert/key, optional server cert) + MQTT CA/client-cert
  (`tls_set`); `TargetConfig` cert path fields; compliance「双向认证」→ addressed.
  Live cert validation on real gear 待核实.
- ✅ **Audit → SIEM forwarding** — `iaiops/core/governance/forward.py` +
  `iaiops audit forward --sink syslog|http` (at-least-once since-cursor). Follow-up:
  auth header / bearer token for authenticated SIEM collectors.
- ✅ **Secret rotation** — `iaiops secret rotate` re-encrypts the store under a new
  master password (read from `IAIOPS_NEW_MASTER_PASSWORD`, never argv).

## Ecosystem / edge packaging (Margo)

The 13–19 November community workstreams (LF Energy listing, eKuiper examples,
Tahu interoperability and Margo follow-up) are tracked in
[`COMMUNITY-INTEGRATION-HLD.md`](COMMUNITY-INTEGRATION-HLD.md). The first software
smokes live under `demo/ekuiper` and `demo/sparkplug-tahu`; wider coverage remains
open as described there.

**2026-11-13 scope correction:** the sandbox maintainer confirmed that workload
update is not currently specified or implemented; fresh deployment and removal
are the supported operations. The trial below verified both. In-place update is
a future capability, rather than a blocker for that supported-operation trial.
See [sandbox #490 clarification](https://github.com/margo/sandbox/issues/490#issuecomment-6815806491).
> Positioning + gap in `docs/MARGO-ALIGNMENT.md`. iaiops is a natural **Margo edge application**
> (governed, neutral, air-gap friendly). **NOT Margo-compliant yet** — packaging is delivered and
> the official Application Supplier CTT passed on Ubuntu 24.04 for 0.33.0; the
> 0.34.0 run reported one disputed failure. The released 0.34.0 package deployed
> through the official sandbox WFM and Compose device, with OTLP receipt; safe
> in-place update is not supported by the current sandbox and is not a gate for
> its supported fresh-deploy/delete lifecycle. Commercial WFM and immutable-host
> validation remain `待核实`.
> See `docs/MARGO-CTT-VALIDATION.md`. Contributor-first (free); paid
> membership only on customer pull.
- ✅ **Container (OCI) image per edition profile** (2026-07-15) — reproducible, headless MCP
  entrypoint, non-root, read-only-rootfs friendly (`deploy/margo/Dockerfile`). CI
  (`publish-image.yml`) builds multi-arch images per profile on every release tag, **cosign-signs
  them** (public key `deploy/margo/cosign.pub`), and pushes
  `ghcr.io/industrial-aiops/iaiops:<version>-<profile>`. The tag→PyPI race that silently broke the
  v0.12–v0.14 image builds is fixed (CI now waits for the wheel to land on PyPI).
- ◐ **Margo application description — hosted + signed + CI-linted** (2026-07-15; rc.3 migration
  2026-10-16) — `deploy/margo/margo.yaml` validates against the Margo `v1.0.0-rc.3` schema. CI
  publishes the Application Package (`ghcr.io/industrial-aiops/iaiops-margo:<version>`) and its
  Compose component (`ghcr.io/industrial-aiops/iaiops-compose:<version>`) as signed OCI artifacts.
  The published 0.33.0 component's direct-YAML OCI layer **does not meet** the rc.3 Compose
  Archive format, despite the CTT pass. The published 0.34.0 component corrects the archive
  format; its signed registry manifest is verified and the official sandbox Compose device
  fetched the component by OCI repository/revision during a successful deployment.
  A signed release tarball is a mirror. `tests/test_margo_package.py` lints descriptor ↔ profile
  menu ↔ pip extras ↔ build matrix ↔ version pins. Secret-reference semantics remain open in
  margo/specification#145; the 0.33.0 CTT passed on Ubuntu 24.04. The 0.34.0 sandbox WFM/device
  deploy, MCP authentication and local OTLP receipt are recorded in
  [the lifecycle trial](evidence/margo/sandbox-wfm-compose-v0.34.0-2026-11-10.md).
- ✅ **On-box LLM brain option — documented + deployable** (2026-07-15) — `docs/AIRGAP.md` (three
  tiers: deterministic diagnosis needs no LLM at all; `rca_narrate` → on-box Ollama for narration;
  fully local MCP copilot as a documented pattern) + `deploy/airgap/compose.yaml` (signed iaiops
  image + pinned Ollama on an internal-only network, no published LLM ports) +
  `tests/test_airgap_compose.py`. Still `待核实`: a live narration pass against a real Ollama on
  real edge hardware, and any verified local-copilot client/model pairing.
- ◐ **Margo conformance run** — the official Application Supplier CTT runner passed against the
  released v0.32.0 OCI package on Ubuntu 24.04 (67 checks: 61 passed, 0 failed, 0 warnings,
  1 not run, 4 not applicable, 1 info). The released v0.33.0 OCI package passed the same counts
  on Open-test Ubuntu 24.04.4, after a matching macOS preflight. The published v0.34.0 package
  reported **FAILED** (79 checks: 73 passed, 1 failed): CTT treats a Compose exporter default
  expression as a literal non-OTLP exporter, though Docker Compose renders it to `none`.
  This is tracked in [upstream #19](https://github.com/margo/conformance_test_toolkit/issues/19). Reports and limits are in
  `docs/MARGO-CTT-VALIDATION.md`. A structural pass alone is not a *Margo-compliant* claim.
- ◐ **Optional local OTLP health metrics (released in 0.34.0)** — export only process uptime
  and audit counts, off by default and blocked by `IAIOPS_NO_EGRESS=1`; the published wheel's
  Ubuntu loopback receiver test passed (11 tests), including no audit-secret export.
  The published container also exported the four metrics to a receiver on Open-test's private
  Docker bridge; [raw protobuf evidence](evidence/margo/otlp-metrics-v0.34.0-2026-11-09.pb)
  and a [trial record](evidence/margo/compose-host-v0.34.0-2026-11-09.md) are retained.
  Current CTT statically checks Compose OTEL variables; its runtime row remains `NOT RUN` even
  after declaration. The WFM-deployed 0.34.0 container subsequently exported the four declared
  metrics to a standalone official OpenTelemetry Collector on the sandbox device; the optional
  sandbox observability stack was not installed.
- ◐ **Official sandbox WFM/Compose-device lifecycle** — [`MARGO-SANDBOX-RUNBOOK.md`](MARGO-SANDBOX-RUNBOOK.md)
  guided the lab run on `test-llm` (Symphony/MIS/Harbor) and `Open-test` (Compose device).
  The released 0.34.0 Application Package was imported into WFM; its signed OCI component was
  fetched by the device; both default and OTLP-enabled instances reached `INSTALLED` with healthy
  containers, authenticated MCP access, Collector receipt, and verified deletion. See
  [the exact trial record](evidence/margo/sandbox-wfm-compose-v0.34.0-2026-11-10.md).
  **In-place update is still `待核实`:** reapplying the same name created a second deployment,
  and deleting the first removed its named state volume. The sandbox client also calls
  `docker compose down --volumes` during update; see
  [sandbox #490](https://github.com/margo/sandbox/issues/490). The sandbox CLI falsely printed
  success for a rejected parameter override ([sandbox #491](https://github.com/margo/sandbox/issues/491)),
  so WFM/device state was checked directly.
  Commercial WFM, immutable-host and OT-hardware validation remain separate.
- ◐ **Compose Archive release correction** — 0.34.0 publishes the deterministic single-layer
  `.tar.gz` archive with rc.3 media types and required annotations. The published digest and
  signature are verified. Open-test manually pulled and extracted the published archive with
  ORAS 1.3.0; the sandbox device agent later fetched it by OCI repository/revision and deployed
  it. The CTT does not check this format.
- ✅ **Report the CTT blind spot** — [margo/conformance_test_toolkit#18](https://github.com/margo/conformance_test_toolkit/issues/18)
  documents the published 0.33.0 false positive and asks for component manifest/archive checks.
- ✅ **Margo SUP feedback (2026-11-09)** — contributed the RS-485 serial-port conflict and
  reservation use case to [#66](https://github.com/margo/specification-enhancements/pull/66#issuecomment-6730346103),
  and asked [#103](https://github.com/margo/specification-enhancements/pull/103#issuecomment-6730348290)
  to specify audit-volume retention and a bounded readiness wait for Compose updates.
- ⏳ **Immutable-host validation** — live deploy on a candidate immutable edge OS (IGEL OS or
  equivalent), captured as a `待核实 → verified` row like every hardware pass.

## Packaging / DX
- ✅ **Per-protocol named MCP entry points** (`iaiops-mcp-opcua` … + per-edition
  `iaiops-mcp-fab` / `-energy` / `-building` …) — thin shims over `IAIOPS_MCP`,
  data-driven from the profile menu (`mcp_server/entrypoints.py`); reuse the same
  `server.main`. Sugar; the `IAIOPS_MCP` env already delivers the capability.
- **OPC-UA FX / TSN** roadmap watch (2026 certification) as a future credibility point.

## Standing release debt
- ⚠️ **PyPI token — STILL OPEN as of 2026-07-19.** The same token was re-exposed in chat
  for the 0.7.0 AND 0.8.0 publishes and MUST be revoked; mint a fresh industrial-aiops
  token, keep it in `~/.pypirc` / a secret manager, never paste it into a conversation.
  Releases since then (through 0.17.0) have used the credentials already stored in
  `~/.pypirc` with no token in chat — but if that file still holds the exposed token,
  the exposure is live. Revoking it is the only fix; nothing in this repo can do it.
  **Structural fix (2026-10-15):** `.github/workflows/publish-pypi.yml` publishes on tag
  via **Trusted Publishing** (OIDC) — once the trusted publisher is registered on pypi.org,
  no API token needs to exist at all, and the old one can be deleted rather than rotated.
  The release then needs no local upload: `gh release create --target main vX.Y.Z` tags,
  and PyPI → images → registry follow in CI.
- ✅ (as of 2026-08-02) Published all channels: **iaiops 0.21.1** + **iaiops-energy 0.1.11** — PyPI, GitHub
  Releases (with the signed Margo package), the MCP registry
  (`io.github.industrial-aiops/iaiops` + `…/iaiops-energy`, auto-published from CI via
  OIDC on tag), SkillHub ×10, and 5 signed profile images. Glama needs no per-release
  step — it re-renders the GitHub README itself (re-checked 2026-10-13).
- **Release order that works** (learned twice): PyPI first — the image and registry
  workflows both gate on the PyPI simple index — then `gh release create --target main`
  so the release exists before the Margo-package job attaches to it. If one image matrix
  leg fails to resolve the new version, that is a stale PyPI CDN node: `gh run rerun
  <id> --failed` a few minutes later, do not re-cut the version.
