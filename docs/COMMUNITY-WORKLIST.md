# Community worklist

Updated 2026-12-26. Current PR/issue state is in the refreshed
[API ledger](COMMUNITY-CONTRIBUTIONS.md); historical plans and dated observations
are retained in [the frozen history](COMMUNITY-WORKLIST-HISTORY.md). This list
creates no scheduled task. Synthetic/source tests do not establish field acceptance.

## PR #295 — eKuiper / independent Tahu interoperability

[Overlap review, exact evidence and gaps](community/PR295-REVIEW.md).

- [x] Compare original #295 head `3ac38dae` with main `dc0e92bf`, merge main into the existing feature branch, keep its independent examples without duplicating core fixes.
- [x] Recognize released parent NDEATH/history-cache/SUBACK readiness fixes. Setup targets 0.37.0; November 0.34.0 live records remain historical.
- [x] Pin all three Tahu encoder source hashes, bound subprocess execution and check PUBACK completion; remove obsolete tap startup sleep.
- [x] Add six independently encoded offline datatype/device/history cases; 82 focused decoder/tap regressions pass. Ruff/format and Bandit Medium+ pass.
- [x] Diagnose existing Modbus container CI failure: unpinned server API rejected identity. Pin fixture to locked pymodbus 3.14.0 and expose its version; rerun full CI before a pass claim.
- [ ] Separately review declared Modbus dependency range against post-3.14 API changes; a pinned fixture does not validate every allowed 3.x version.
- [ ] Run expanded device lifecycle through real MQTT, then eKuiper 2.4.2 with installed 0.37.0. Docker daemon unavailable during this review; no new live pass.
- [ ] Assess broker restart/reconnect/Last Will, eKuiper source subscription readiness, declared event-time/late-data policy, TLS/auth and wider DataSet/Bytes/Template coverage. Current windows use processing time.
- [ ] Keep Draft until scoped live acceptance is recorded. Commercial EoN, physical meter and TCK/certification are separate.

## Margo PR4 / Plugfest evaluation

[Difference assessment](MARGO-PR4-EVALUATION.md), [English demo/setup](../deploy/margo/pr4/README.md),
[local verification receipts](evidence/margo/pr4-evaluation/README.md).

- [x] #308 merged into main `dc0e92bf`; latest-head and merge CI passed. Independently rebuilt delivery SHA-256 and both OCI manifests match receipts.
- [x] Pin core `21f6129` / Compose `ae73f79`, prepare separate `0.37.0-pr4.1` descriptor/OCI kit using official immutable 0.37.0 runtime; verify schema, 23 regressions and ORAS pulls.
- [x] Verify runtime signature and isolated local Docker CLI fixture, restart hashes and cleanup. No network/ports/secrets; no device acceptance implied.
- [ ] Agree registry namespace/trust, sign/publish/verify evaluation artifacts.
- [ ] Obtain independent WFM/Target vendor pairing, then second vendor pair on identical digests. Record architecture, Compose configs/volume, onboarding/status/cleanup and MIAF identity/trust.
- [ ] Separately validate MCP access/secret provisioning and Collector endpoint injection/reception; offline candidate exports no metrics. On/off health metrics must not export OT values or audit rows.
- [ ] Validate supported same-version reconfiguration/state retention with #201; restart is not upgrade/rollback evidence.
- [ ] Confirm participation details/deadline with organizers before attendance; no registration or outreach performed.

## Existing Margo contribution follow-up

- [x] CTT #16/#20/#21 merged; #21 target is dev. #18/#19 closed. Remaining seven Archive rules REG-026/028/030–034 tracked by #22.
- [ ] Await #22 scope/implementation planning and check published CTT release inclusion. No implementation ownership or full-conformance claim.
- [ ] Symphony #92: follow maintainer review of concurrent bundle/version scenario; rerun pinned original/fixed/race/vet when dependencies and lab are available.
- [x] Symphony #93 rebased by merging main, obsolete conversion removed, readiness-only candidate `fc7ef8d` pushed; local race25/vet and fork Linux focused checks passed.
- [ ] Await #93 and Sandbox #545 review; latest-main two-release onboarding and real WFM/device refusal remain pending. Offline fixtures do not replace lab tests.
- [x] #490/#491 closed. #490 closure states updates are unsupported; it is not a verified state-retention fix. #545 covers residual CLI failure/cleanup handling.
- [ ] Track #201, parameter precedence #237 (merged pre-draft), digest pinning #239/#238, SUP #103/#168, MIAF #94 and CTT tasks #519–#522. Avoid duplicate work; closed SUP #66 is not accepted.

## Fledge / PIVOT / Sparkplug

- [x] Own #299–#308 merged (except old #295 Draft). #300 parent-death fix is released since 0.35.0, not merely main-only.
- [x] Tahu #472 ECA check is SUCCESS, last run 2026-12-02. User registration/signing/revalidation completed; no repeated legal setup task.
- [ ] Await Tahu #472 review; check overlap with #398. PR remains open.
- [x] Fledge #1748 submitted; PIVOT #2 findings posted as discussion, not an implementation PR. Native reason/callback boundary probes passed at pinned source.
- [ ] Await Fledge/PIVOT feedback; run real service/delivery-plugin build/capture and demonstrate Fledge data → coverage/anomaly/evidence. Native callback scaffolding is insufficient.
- [ ] Complete independent encoder/broker comparison for Sparkplug validity example; no new MQTT client or guessed site semantics.

## OPC Foundation / LF Energy / platform integration

- [ ] UA Cloud Library: run existing multipart stream-length patch/Web tests on private service before submission; source candidate is not a reproduced HTTP defect.
- [ ] SEAPATH: run native LVM failure tests and real timer/node_exporter freshness scenario before proposing a fix. No protection/control claim.
- [ ] FledgePOWER / energy: identify simulator/lab partner for bounded IEC-104/DNP3/IEC-61850 evidence using separate energy repository.
- [ ] OPC UA vendor PKI/CRL provenance and IGEL/AGNES API integration require independent platform/partner acceptance.
- [ ] #281/#284: reconcile V1 conflict, obtain actual importer, device sample and no-hard-link removable-media validation before removing release hold.

## Channel and materials maintenance

- [x] Read-only API refresh covers 30 contribution records; historical states removed from active ledger and moved out of current work queue.
- [ ] ClawHub core skills still list 0.34.1 vs PyPI 0.37.0. Review packaged content/version parity before a separately authorized channel release.
- [ ] Keep download windows/source timestamps and acquisition/usage distinctions in material updates. No telemetry is added; downloads/clones are not confirmed users.

## Working routine

Read current source and existing issues first, reproduce one bounded problem with
pinned versions, prepare small reviewable tests/docs, then respond only within
explicitly authorized outreach. Record observations, evidence limits and next action.
Refresh the ledger with `python3 scripts/community/refresh_contribution_tracker.py --write`.
Do not replace historical failures with new assertions or count a submission as acceptance.
