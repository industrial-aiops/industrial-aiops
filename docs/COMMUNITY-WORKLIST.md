# Community worklist

## Local acceptance follow-up — 2026-12-29

- [x] Merge [#327](https://github.com/industrial-aiops/industrial-aiops/pull/327) into `main` at [`56cc8bbb`](https://github.com/industrial-aiops/industrial-aiops/commit/56cc8bbb1e7d50ee41459e40609961c44c429423). [Verification](VERIFICATION-RECORD.md#local-filesystem--tls--published-runtime-follow-up--2026-12-29) records the review and rerun.
- [x] Review OPC #329 bot comment: merged `a425a08`, approved, three successful checks; no `/azp run` or outbound reply needed.
- [x] Actual mounted FAT32 disk-image export/revalidation/overwrite/interruption probe; preserve zero-byte placeholder/orphan limitation.
- [x] Verify all eight Mosquitto transport cases with matching TLS or broker diagnostics. Confirm that valid credentials fail a negative control and that cleanup preserves a separate run.
- [x] Verify the published 0.37.0 factory image's default UID, read-only filesystem, MCP response, persisted audit rows and each complete Collector export. Both default and no-egress cases finish with zero records.
- [x] Released-source Fledge core 3.2.0 + notification 3.1.0 + asset 3.1.0: 12 cleanup cycles; not a packaged/historical/soak matrix.
- [x] Verify the acceptance drivers, tracker, MQTT, MCP and telemetry with 101 local regressions. Separate enterprise HTTPS and recovery checks pass in the private repository.
- [ ] Confirm that the receiving importer rejects incomplete exports. Repeat interruption and recovery on authorized physical media, exFAT and SMB. Keep #281/#284 in Draft.
- [ ] Test Sparkplug payloads and lifecycle over TLS with an authorized edge node. Retain the separate TCK check.
- [ ] Verify Fledge packaged versions under sustained load. The 12 local cycles used release sources.
- [ ] Full Linux Margo WFM/Target/PR4 and IGEL/API/equipment acceptance; do not substitute local container tests.
- [ ] Real SIEM/auditor/AD and elapsed long-term retention/custody acceptance remain separate.

[Commands, provenance and limits](community/2026-12-29-local-acceptance.md).

## Scan Drafts and IGEL refresh — 2026-12-29

- [x] Refresh #281 to main `2fc8e18`; supersede the old MQTT retry workaround and fix four actual offline-input boundary failures. 212 related regressions pass.
- [x] Refresh stacked #284 from #281; 231 scan/CLI/storage/evidence regressions and independently installed unpublished-wheel validate/export checks pass.
- [x] Final-head full CI: #281 `f97face` / 52469861968 and #284 `799667f` / 52469966757 pass all eight selected jobs; both remain Draft. Their synchronized main baseline is `2fc8e18`, before the separate IGEL source update.
- [ ] Retain both Drafts until IA-06 receiving importer, authorized physical sample and actual FAT/exFAT/SMB media/interruption acceptance. CI/fixtures do not close these gates.
- [x] Refresh the English IGEL evaluation to package metadata 0.37.0; fresh pip installs and default 90-second demos pass on macOS/Python 3.14.6 and Linux/Python 3.12.13 with pymodbus 3.17.0.
- [x] Fix the synthetic endpoint timeout exposed by current-pip retries; 39 demo/script/profile regressions and static checks pass. Product timeout defaults and OEE coverage floor stay unchanged.
- [x] Review exact IGEL #325 head `d321e1e`, pass full CI 52470592789 and merge main `6928942`; fast-forward the existing delivery/igel-evaluation-033 link and verify a fresh remote clone against executed source hashes.
- [ ] Keep actual IGEL/UMS/IMH/IMC, capture visibility, API/event schema, cross-host clocks and physical/customer acceptance pending.
- [x] OPC Foundation UA-CloudLibrary #329 is approved and merged as `a425a08`; upstream CI/field acceptance are not inferred from merge.

[Current English handoff](../deploy/igel/evaluation/README.md),
[executed evidence](../deploy/igel/evaluation/VERIFIED.md).
The scan implementation remains on #281/#284 and is not included in this main-based IGEL package.


## Four-direction execution — 2026-12-28

- [x] Review and merge dependency #313–#316 after exact-head CI, combined regressions and nonpublishing cache/Buildx smoke.
- [ ] Keep #317 open for authorized EtherCAT acceptance; both-version Darwin/Linux native import/API checks passed, no wire/device test.
- [x] Reproduce Sparkplug broker-restart cache/subscription failure; own #323 candidate passes 11 actual lifecycle checks and 121 regressions.
- [x] Complete own #323 final source review/full CI 52319586733; merge main 3120ca5. Retain TLS, broader EoN/TCK, event-time and real-device gates.
- [x] Bound original Queue repeats: 50 pass in 253.798 seconds; no demonstrated Queue source defect or speculative fix.
- [x] Reproduce Fledge indirect recursive-make loss: native serial fallback and emulated full-build failure; submit #1758, DCO SUCCESS.
- [ ] Track Fledge #1758, existing notification-service #111 and core documentation #1748 separately.
- [x] Reproduce actual OPC multipart failure against private PostgreSQL; identical final test gives original 99/1 vs candidate 100/0; submit #329.
- [x] Confirm maintainer approval and three successful upstream checks on OPC #329. See the [targeted receipt](evidence/local-acceptance-2026-12-29/opc-329.json).
- [x] Verify current SEAPATH 835 tests / 99.84% coverage and six actual timer/exporter synthetic cases; retire already-covered old draft.
- [ ] Keep Galaxy/Molecule/target deployment and real LVM/equipment/customer validation NOT RUN.
- [x] Observe first actual scheduled full CI 52269929517 and first dependency-update cycle.

[Four-direction results](community/2026-12-28-four-directions.md) includes exact pins, receipts, failed controls and limits. These are
source/synthetic results, not a new package release or hardware certification.


Added 2026-11-16. Maintain this list during normal project work; it does not
create a scheduled automation. Actual participation and PR states are recorded in
[COMMUNITY-CONTRIBUTIONS.md](COMMUNITY-CONTRIBUTIONS.md), including the account's
existing Tahu #472 and Margo submissions. Planned directions are not completed registrations. No paid membership,
registration, outreach or upstream submission is implied by this list.

## PR #295 live progress — 2026-12-28

- [x] Merge current main without restoring old contribution/HLD states.
- [x] Run independently installed iaiops 0.37.0 with checksum-verified eKuiper 2.4.2 and a digest-pinned loopback broker.
- [x] Pass 11 Tahu live checks, including gaps/history/original freshness/death/rebirth; retain nine PUBACK and post-decoder frame hashes.
- [x] Prove eKuiper source consumption using a filtered probe, successful result SUBACK, quality filtering, count three/sum 60, silence and empty API cleanup.
- [x] Pass 102 related offline regressions and changed Python Ruff/format/Bandit Medium+.
- [x] Reconcile final #321 ledger/evidence into this head and add upstream #111 to the structured contribution registry.
- [x] Review exact final heads and pass current CI; merge #321 (`a38ac01`), then mark #295 ready and merge (`d8192a3`).
- [x] Reproduce broker-restart subscription/cache failure and verify actual Last Will; unpublished candidate passes 11 live checks and 121 relevant tests: [lifecycle receipt](community/2026-12-28-sparkplug-lifecycle.md).
- [x] Review and integrate lifecycle #323 after full CI52319586733; main `3120ca5`. Broader EoN/event-time/TLS/equipment gates remain open.

[Receipt and limits](community/2026-12-28-pr295-live.md). Earlier NOT RUN snapshots
below are historical; their original receipts are unchanged.

## Current Margo execution results — 2026-12-27

[Exact pins, original/fixed controls and Linux evidence](community/2026-12-27-margo-rerun.md).

- [x] Resolve Go 1.25.10 download; complete the frozen #92 original/fixed/race/vet runner.
- [x] Refresh #92 to current development and its workload-target model (`e6e1d40`); current original still reproduces version 1, candidate race25/vet and focused Linux CI pass.
- [x] Refresh #93 to current main/Sandbox pin (`f33fae7`); current PENDING/FAILED originals create rows, candidate manager/vendor race25/vet and focused Linux CI pass.
- [x] Refresh Sandbox #545 to current main (`59db798`); original still fails three cases, candidate seven cases/shell checks and focused Linux CI pass.
- [x] Push all three existing PR branches and update their descriptions with exact evidence; no duplicate PR or separate maintainer comment.
- [ ] Await upstream review and run actual WFM/device HTTP/state/restart acceptance on an authorized lab.
- [x] Complete Fledge actual loaded-plugin/service single/window positive cases on pinned source and synthetic loopback data: [four + four matched callbacks](community/2026-12-27-fledge-live.md).
- [x] Localize and fix Fledge disable/delete SIGABRT on pinned current-develop core/service with the official asset plugin; native 112 cases, focused 50 repeats, stock 40/capture 10 cleanup cycles, ten rule-update/direct-delete cycles and same-name callback recovery pass: [cleanup fix and receipts](community/2026-12-28-fledge-cleanup.md).
- [ ] Track [notification-service #111](https://github.com/fledge-iot/fledge-service-notification/pull/111): DCO SUCCESS, REVIEW_REQUIRED, no new comments/reviews/inline requests as checked 28 December; released version matrix remains unverified. Keep #1748 separate.
- [x] Repeat unchanged original Queue source 50 with adequate budget; all pass in 253.798 seconds. No Queue product failure demonstrated.
- [x] Complete matching-target emulated install and native reduced control; submit evidence-backed Fledge #1758.
- [ ] Extend arrival/source-time interpretation only with declared ordering assumptions; the default two-worker failure remains retained.

This closes local source/API and contributor-fork CI gates only. It supersedes the
earlier prepare-only/toolchain-blocked status below.

## Earlier execution handoff — 2026-12-27

- [x] Refresh own #92/#93/#545, Fledge #1748 and Tahu #472 heads and feedback; no new unanswered maintainer request in this sweep.
- [x] Prepare [current pinned validation handoff](community/2026-12-27-validation-handoff.md); retire superseded #93 conversion/name-collision instructions.
- [ ] Run #92 original/fixed concurrency/race/vet and fresh #93 WFM/device refusal on authorized lab instances.
- [ ] Build/load the Fledge capture plugin through the actual service; capture single/window/clear callbacks with provenance.

This is preparation, not a new runtime pass or upstream submission. Original dated
records below remain historical; current source pins take precedence.

## Laboratory result evidence — development and community candidate

[Dedicated worklist](LAB-EVIDENCE-WORKLIST.md), [contract](LAB-EVIDENCE.md).
[Packaging/phase plan](PHARMA-LAB-ROADMAP.md) retains the existing monorepo and
separate manufacturing/lab capabilities; no new service or permanent fork.
Synthetic evidence schemas, negative/invalid/missing distinctions and reproducible
failure fixtures are candidate MIT contributions. Real customer validation stays
NOT RUN. No SiLA/Allotrope/Margo upstream submission or standard adoption is implied.

## PR4 evaluation / Plugfest preparation

[Difference assessment](MARGO-PR4-EVALUATION.md) and [English demo/setup guide](../deploy/margo/pr4/README.md).

- [x] Review [PR #308](https://github.com/industrial-aiops/industrial-aiops/pull/308): independently rebuild the delivery kit and match its recorded SHA-256 and both OCI manifest digests. All six CI jobs passed for implementation commit `ca6b139`; source integration is tracked by that PR. Artifact publication and vendor acceptance remain separate gates.

- [x] Pin PR4 core `21f6129` and Compose `ae73f79`; record source hashes/license and inspect actual rc.3 rejection under the PR4 schema.
- [x] Prepare separate `0.37.0-pr4.1` evaluation descriptor/profile, digest-pinned official 0.37.0 runtime and deterministic OCI-layout/delivery-kit builder.
- [x] Include all config assets; use isolated named state, no network/ports/secrets, and a scripted synthetic evidence workflow through the existing governed CLI.
- [x] Pass PR4 core schema controls, 23 focused/package regressions and static checks; independently read/pull both OCI layouts with ORAS 1.2.0.
- [x] Verify the runtime image signature with the committed public key; replay the official image on local Docker, verify health/evidence and unchanged restart receipts, export evidence and remove only the temporary project/volume.
- [x] Prepare English instructions, a short demo script and an empty two-vendor acceptance template. Empty pairing fields are NOT RUN, not local Docker results.
- [ ] Agree registry namespace and trust/signing policy; transfer, sign and verify the evaluation artifacts. Prepared OCI references are not currently published by this work.
- [ ] Obtain one independent WFM/Workload Target pairing, then a second vendor pair; verify onboarding/install/status/cleanup against identical digests.
- [ ] Confirm architecture, Compose configs, writable volume and MIAF trust/identity setup with each platform supplier. Core schema success is not MIAF or platform acceptance.
- [ ] Separately validate MCP access/secret provisioning, Collector endpoint injection/reception and platform/container observability; this offline candidate exports no metrics.
- [ ] Run same-version reconfiguration/audit retention only where explicitly supported (#201); a local container restart is not upgrade/rollback evidence.
- [ ] Confirm Plugfest registration deadline and participation details with organizers before scheduling attendance; no registration or outreach performed here.

[Local verification and artifact identities](evidence/margo/pr4-evaluation/README.md).

## Symphony #93 / Sandbox #491 implementation follow-up — 2026-12-17

- [x] Inspect latest Symphony main `58f8bb1` and Sandbox main `3239ba39`; the old conversion/port-override paths are superseded upstream.
- [x] Refresh #93 on main, remove obsolete conversion changes/tests and keep deployment readiness/HTTP error guards. Complete PENDING/FAILED fixtures write rows on original main; candidate `fc7ef8d` rejects them without writes.
- [x] Manager/vendor tests with race repeated 25 times and vet pass locally; the focused fork Linux/Go 1.25.10 job also passes. Upstream CI approval is separate.
- [x] Submit [Sandbox #545](https://github.com/margo/sandbox/pull/545) for remaining interactive false success/zero exit and non-interactive set-e cleanup; 7 offline tests pass, with 3 failures on original main.
- [ ] Await maintainer review of #93/#545; address further comments on the existing PRs.
- [ ] Fresh latest-main two-release onboarding and real WFM/device refusal checks remain pending: lab SSH to 192.168.1.23 timed out. No new live deployment was attempted.

[Detailed evidence and limits](community/2026-12-17-margo-readiness-cli.md).

## CTT completion and remaining coverage — 2026-12-16

- [x] #21 merged into dev as `a3167b2`; #18 closed. Maintainer independently retested `1177fbe` (race/vet, unreadable-archive NOT RUN reporting and released 0.33.0 rejection / 0.34.0 Compose acceptance).
- [x] Remove both dated follow-up sections from the upstream documentation (`ec4f845`); checks and fixture provenance retained.
- [x] Create one [remaining-rule tracking issue #22](https://github.com/margo/conformance_test_toolkit/issues/22) at the maintainer's request, covering REG-026, REG-028 and REG-030–034 with proposed acceptance tests.
- [ ] Await scope/implementation planning on #22. No owner/deadline commitment and no claim that the seven checks are implemented or validated.
- [ ] Check release inclusion before reporting released CTT support; dev merge is confirmed but does not establish a published release, full conformance or device acceptance.

## Margo review sweep — 2026-12-13

[Checked sources, outcomes and limits](community/2026-12-13-margo-followup.md).

- [x] Check own Margo PRs/issues, tracked specification topics and forum topic 43.
- [x] Reply to Symphony #92 with the pinned concurrent-poll scenario; [receipt](https://github.com/margo/symphony/pull/92#issuecomment-7664137635). This is a source/test clarification, not a fresh passing run.
- [ ] Retry the pinned #92 original/fixed/race/vet workflow when Go 1.25.10 and Sandbox `64d7a743` downloads are available; this attempt was blocked before test execution.
- [ ] #93 still needs exact EasyCLI/NBI lab evidence for distinct versions, plus independent incomplete-package refusal. No new maintainer feedback; do not duplicate the existing reply.
- [x] Confirm specification #237 merged into pre-draft on 2026-12-08.
- [ ] Validate #237 parameter precedence (user value, then default, otherwise omit), no unresolved null/empty serialization, no carried-forward absent target and explicit empty parameter map. Spec merge alone does not establish Sandbox/client support.
- [x] Note SUP #66 closed without merge on 2026-12-04; track successor SUPs rather than treating its original proposal as accepted.
- [ ] Follow SUP #103's 2026-12-11 application-vendor composition discussion and #168; keep named-volume retention/readiness questions open. No request to modify our code was posted.
- [x] CTT #21 re-review completed and merged on 2026-12-16 (see completion entry above); #201 remains awaiting response as of the dated sweep.

## Weekend validation queue — updated 2026-12-02

Local review-gate tests passed (39) on 2026-12-07 during the authorized merge
review. Native builds, upstream patch execution and real lab validation remain
in the weekend queue. Required PR CI is separate.
[Exact review tasks, source pins, evidence limits and reply draft](community/2026-12-02-weekend-validation.md).
Order: finish Margo #92/#93, actual Fledge service/plugin capture, Sparkplug
validity example; continue SEAPATH and OPC Foundation research with local fixtures.
No new upstream submission is implied.

## Margo #201 contribution entry — 2026-12-03

[Research and proposed acceptance appendix](community/2026-12-03-margo-201-contribution.md).
Offer the assigned SUP owner a same-version, state-preserving reconfiguration
fixture. Coordinate desired-state/status mechanics with #156 and the current
completed read-receipt proposal (#77, adoptedManifestVersion). Keep app downgrade
compatibility and authorization with the supplier/operator. The 0.34.0 trial was
new deployment plus explicit deletion, not a reproduced in-place state-loss bug.
All new environment validation stays in the weekend queue. The offer was posted
after user approval on 2026-12-03; see the research report for the comment receipt.

## Margo follow-up queue — 2026-11-24

Recorded while the contributor is traveling without the test environment.
No new upstream submission or hardware/runtime validation is implied.

- [ ] **First, close existing review loops:** [Symphony #92](https://github.com/margo/symphony/pull/92)
  needs a concise concurrency scenario and minimal reproducer; [#93](https://github.com/margo/symphony/pull/93)
  needs the exact onboarding requests/EasyCLI reproduction for distinct versioned
  artifacts with the same application ID/name when the environment is available.
  The travel/update reply is posted; await feedback before repeating it.
- [ ] **Read now; test later:** review [digest pinning #239](https://github.com/margo/specification/pull/239)
  and [immutability issue #238](https://github.com/margo/specification/issues/238)
  against existing package/component/image receipts. Distinguish digests at each
  layer, tag mutation, and runtime image references; do not claim implementation.
- [x] Review [allowEmpty #237](https://github.com/margo/specification/pull/237)
  merged into pre-draft on 2026-12-08; runtime checks remain in the dated sweep above.
- [ ] Track CTT tasks [#519](https://github.com/margo/sandbox/issues/519),
  [#520](https://github.com/margo/sandbox/issues/520),
  [#521](https://github.com/margo/sandbox/issues/521),
  [#522](https://github.com/margo/sandbox/issues/522): requirement-ID mapping and
  coverage gaps. Existing assignees are working on them; clarify title/body scope
  before contributing, and avoid duplicate implementation.
- [ ] Follow [MIAF credentials #94](https://github.com/margo/symphony/pull/94)
  (Draft; SVID rotation remains open) and [EasyCLI logs #518](https://github.com/margo/sandbox/issues/518)
  (assigned). Observation only until a concrete uncovered problem is identified.
- [x] CTT #21: address the four required review points in `1423179` and push the original PR (2026-12-12).
- [x] Preserve digest-pinned 0.33.0 rejection / 0.34.0 acceptance; pass 76 tests/subtests, five race repetitions and go vet locally; post results.
- [x] CTT #21 maintainer re-review and dev merge completed (2026-12-16).
- [x] Confirm #21 merged into dev and #18 closed; remaining Archive rules now tracked in #22. No complete conformance/device acceptance is implied.
  [Result receipt and exact commands](community/2026-12-12-ctt21-review.md).


## Authorized submissions — 2026-11-17

- Fledge: [PR #1748](https://github.com/fledge-iot/fledge/pull/1748), notification
  evaluation-data documentation; submitted after review, not yet accepted/merged.
- PIVOT: [existing issue #2 comment](https://github.com/fledge-power/fledgepower-pivot-model/issues/2#issuecomment-6946004370),
  lossless example observations and schema/API clarification; not an implementation PR.
- Full Fledge service/plugin validation and typed PIVOT bindings remain open.

## Contribution follow-up entry point

Use [the contribution ledger](COMMUNITY-CONTRIBUTIONS.md) for PR content, current
state, ownership, evidence and next action. Its read-only GitHub API refresh command
is documented there. Check this ledger before claiming no upstream submission or
opening another issue; changes made outside this chat are included when verified.

## Maintenance completed on main — 2026-11-16

[PR #299](https://github.com/industrial-aiops/industrial-aiops/pull/299) is merged.
The IGEL source demo now uses the 0.34.1 baseline, both OPC UA installation extras
require pyOpenSSL >=26.4, and five local CA-chain/CRL checks are included. These
changes are on main; they are not a new published package release. All six PR CI
checks passed, including the Python 3.11/3.12 gates and Linux integration contracts.

First research and experiment: [entry-point report](community/2026-11-16-entry-points.md).
PR #300 merged on 2026-11-17: the parent-death refusal is now on main, still
unreleased. Next: Fledge notification context and a full delivery-plugin capture. Keep Margo
state-retention follow-up active. Vendor PKI, CRL provenance checks, IGEL/AGNES and
physical-device validation remain open; community registrations remain planned.

## First experiment — 2026-11-16

Independent Tahu helper payloads reproduced an iaiops parent-node-death cache gap;
regression and fix landed on main in PR #300; no new package release was made. No upstream defect is attributed to
Tahu. Its default-timestamp behavior was also reproduced, but existing PRs #398/#472
already cover it. Other projects have source-backed candidate tasks, not verified
integrations. See the report for exact sources and evidence limits.

## Fledge progress — 2026-11-17

[Local probe report](community/2026-11-17-fledge-notification.md): five actual C++
reason-enrichment cases passed at the pinned notification-service revision.
Current source already attaches evaluation data under `reason.data`; the missing
value claim was not reproduced at this function boundary. Full service/plugin and
version-specific validation remain pending. The documentation was submitted as
[Fledge #1748](https://github.com/fledge-iot/fledge/pull/1748); acceptance remains separate.

## Follow-up — 2026-11-18

[Upstream status and native callback probe](community/2026-11-18-follow-up.md).
Tahu #472 is blocked on Eclipse ECA account/email association, requiring user
confirmation. Fledge #1748 DCO passed and awaits review; PIVOT has no new reply.
Five enrichment outputs reached the native delivery wrapper's capture callback
unchanged; callback-failure and missing-callback checks passed. Test scaffolding
is explicit; actual service/plugin/macro/queue validation remains pending.

## Concrete contribution drafts — 2026-11-17

[Fledge patch and PIVOT experiment](community/2026-11-17-contribution-drafts.md).
A Fledge delivery-guide patch now applies cleanly to pinned develop and its added
RST fragment renders. Submitted as Fledge #1748; PIVOT findings were posted to existing #2. Three PIVOT example files
round-trip in Python with raw quality/time indicators preserved; they are not
assumed to define a JSON Schema. No model API/key was needed for this work.

## Working routine

- Pick one small item per maintenance session, after immediate product defects.
- Read current upstream issues/release notes and record source URL, date and commit.
- Look for a concrete problem affecting users of both projects. Check for existing
  work before duplicating it; do not manufacture issues for visibility.
- Reproduce locally with pinned versions. Separate synthetic, independent-stack,
  reference-sandbox and physical-device evidence. Keep human semantics unconfirmed.
- Record findings as: observation → reproduction → impact → proposed contribution
  → upstream feedback → next action. Prepare small tests/docs/fixes before outreach.
- Check contribution rules/licensing before copying source. Membership, compatibility
  listings and contributor status are distinct; never claim a completed integration
  or certification from a demo. External messages/submissions require explicit direction.

## Active exploration queue

| Community | Potential contribution / first investigation | Mutual value | Status |
|---|---|---|---|
| [Margo](https://github.com/margo/sandbox) | Follow sandbox #490/#491 and CTT #18/#19; reproduce upstream changes before revising our state-retention and conformance claims | Reliable stateful industrial workloads; reference deployment evidence | Existing participation; continue follow-up |
| [Eclipse Sparkplug / Tahu](https://github.com/eclipse-tahu/tahu) | Independently produced BIRTH/DEATH, stale-value, reconnect and alias/sequence cases; compare with our tap/namespace audit and identify reproducible mismatches | Data trust and cross-implementation interoperability | Research and offline Tahu replay started; fix merged via #300; expand offline matrix |
| [LF Edge Fledge](https://lfedge.org/projects/fledge/) | Inspect existing north plugins/API and examples; prototype one read-only path into coverage/incident analysis before proposing another plugin | Give existing industrial data pipelines explainable coverage and incident evidence | Function-level probe passed; full service test pending |
| [LF Energy](https://lfenergy.org/projects/) — FledgePOWER | Inspect current project status and contribution process; seek a simulator-based IEC-104/DNP3/IEC-61850 observation case using iaiops-energy | Reproducible protocol-health evidence for energy gateways | Planned; coordinate with energy repository |
| [LF Energy SEAPATH](https://lfenergy.org/projects/seapath/) | Check workload deployment/observability examples; assess a non-critical read-only collector scenario, with no protection/control claims | Understand operations evidence for virtualized substation workloads | Planned; hardware/partner evidence pending |
| [OPC Foundation open-source ecosystem](https://opcfoundation.org/cloud/) | Start with UA Cloud Library/information-model examples and certificate troubleshooting; keep suggested point semantics separate from operator confirmation | Better model interpretation, diagnostics and reproducible interop reports | Function-level probe passed; full service test pending |

Priority: deepen Margo; start Sparkplug, then Fledge. Explore energy projects
when a concrete lab case or partner appears; keep OPC UA work narrowly scoped.
This ordering is a working preference, not a promise of acceptance by any community.

## Finding log

| Date | Community / source | Observation | Evidence and limits | Next step |
|---|---|---|---|---|
| 2026-11-16 | OPC UA / local asyncua source | Existing vendor trust tests lack CA-chain/CRL scenarios | Added local strict-validator tests; independent vendor PKI and robust CRL provenance checks remain separate | Review reproducible gaps before preparing an upstream report |
| 2026-11-16 | Sparkplug / Tahu pinned Python helper | Parent NDEATH did not invalidate iaiops device-cache reads | Reproduced with external-generated payloads; local regression and fix, offline only | Merged via #300; extend lifecycle matrix; no upstream claim |
| 2026-11-16 | Tahu timestamp defaults | Reproduced equal default timestamps across two calls | Existing PRs #398/#472 found | Follow existing work; do not duplicate |
| 2026-11-16 | Fledge / LF Energy / OPC UA | Reviewed current source/docs/issues; candidate tasks recorded | No runtimes or public uploads executed | Proceed with one local bounded fixture per candidate |

Use a new row for each verified finding. Leave an unsuccessful experiment visible;
do not turn lack of data into evidence that a device or project is healthy.

## Merge review and weekend environment work — 2026-11-25

- PRs #302/#303/#304: reconcile with 0.36.0 main and run current CI before merging.
  These are contribution records and local probes, not completed service integrations.
- PR #281: retain release hold until IA-06 importer/authorized device samples and
  actual FAT/exFAT/SMB no-hard-link media acceptance are available. PR #284 is
  stacked on #281 and retains the same gate. Unit tests cannot close these gates.
- Historical #295 Draft hold: superseded by the 28 December scoped installed-wheel
  acceptance and main merge. Reconnect/event-time/TLS/broader Sparkplug coverage
  remain separate follow-ups; they are not claimed by the merged synthetic demo.
- Weekend (after environment access returns): prioritize Symphony #92 concurrent
  manifest scenario and #93 distinct-version EasyCLI reproducer, then the Fledge
  real-service/plugin capture. Collector reception on a second platform remains
  the separate P1 acceptance task in ROADMAP.md; do not mark it tested here.
