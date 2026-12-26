# Contribution entry point for Margo feature #201

Research checked 2026-12-03. The acceptance offer was posted after user approval.
No new runtime trial, normative requirement or community endorsement is claimed.

## Existing work and ownership

- [Feature #201](https://github.com/margo/specification/issues/201) is OPEN,
  assigned to nilanjan-samajdar and in milestone PR5. It requests a SUP for in-place
  application upgrade, reconfiguration, rollback support and corresponding status.
  Milestone metadata is a planning target, not implementation or a delivery guarantee.
- [Feature #156](https://github.com/margo/specification/issues/156) covers desired-
  state identity/revisions, reporting cadence, retry/dedup/disconnect and failure
  semantics. Coordinate with that work rather than inventing a parallel mechanism.
- [SUP PR #77](https://github.com/margo/specification-enhancements/pull/77) is merged.
  Its PR summary uses observedManifestVersion, while the current
  [completed proposal](https://github.com/margo/specification-enhancements/blob/main/completed/sup_desired_state_read_receipts.md)
  uses adoptedManifestVersion. Adoption means the client holds the revision and
  has begun applying it, independently of outcome; status.state carries outcome.
  The proposal describes the same deploymentId/new digest for content changes and
  monotonic manifest publications across reverts. Do not presume an older Sandbox
  supports the new field just because the proposal is merged.
- [Feature #143](https://github.com/margo/specification/issues/143) addresses
  comparable application version strings. A version comparison cannot establish
  application/data compatibility or authorize a downgrade.

## What the existing trial actually establishes

The [0.34.0 run](https://github.com/industrial-aiops/industrial-aiops/blob/485f06b/docs/evidence/margo/sandbox-wfm-compose-v0.34.0-2026-11-10.md#observed-sequence)
kept the same Compose device and signed application package. The second request
kept the deployment name but added OTLP settings. WFM created another deployment
ID. The operator then explicitly deleted the first deployment; that deletion
removed its named volume and test marker. The second deployment reached INSTALLED
and exported audit-related metrics to the Collector.

This does not establish that reconfiguration or rollback destroyed state. It was
new deployment plus explicit deletion, not in-place lifecycle acceptance. Metrics
receipt also does not prove old audit rows survived. The distinction should remain
in both the forum clarification and any #201 contribution.

## Recommended small contribution

Offer #201's owner an application-supplier acceptance appendix, starting with one
case: change only OTLP configuration on an explicitly targeted existing deployment,
keep signed artifact identities fixed, and verify the application's declared
persistent audit records remain readable afterward. The application supplier
provides the non-secret fixture/state contract; the WFM/device supplier chooses
implementation and an environment supporting the operation.

These are discussion proposals, not statements that current Margo mandates them:

| ID | Case | Proposed evidence / acceptance question |
|---|---|---|
| RC-01 | Same version, configuration changes | Target the existing deployment explicitly; same device/package/component/image digests; declared config changes; retain a non-secret marker and pre-existing canonical audit records; correlate effective operation outcome with adopted manifest revision. A restart is allowed if the declared application policy allows it. |
| RC-02 | Identical request is retried | Does retry converge on the same logical target without creating an unintended second instance or resetting declared persistent state? Link to #156's identity/idempotency contract; a display name is insufficient as identity. |
| RC-03 | Invalid configuration / partial application | Record whether validation refused before apply or partial effects occurred. Distinguish a healthy previous revision from success of the new target. Do not interpret an old installed status as current-operation success. Report retained/changed state and recovery action explicitly. |
| RC-04 | Device is offline or status is stale | A WFM accepting intent does not show the device applied it. Correlate target revision, adoption and outcome; leave unknown/pending until the implementation supplies the required evidence. Do not prescribe a new heartbeat/retry scheme outside #156. |
| RC-05 | Operator requests an older application version | Require app-supplier compatibility information and operator authorization. Publish a new monotonic desired-state manifest carrying the older application content; do not rewind device anti-rollback counters. Observe outcome and declared state compatibility separately. |
| RC-06 | State migration makes rollback unsupported | Can the operator learn that the selected return path is unsupported, and receive a clear refusal/partial outcome rather than an automatic destructive downgrade? A lower version string is not compatibility evidence. Do not invent a descriptor capability flag before the SUP agrees its scope. |
| RC-07 | Explicit uninstall / cleanup | Distinguish the authorized uninstall data policy from update/reconfigure behavior. Removing an explicitly deleted deployment's volume cannot alone be treated as failed state-preserving reconfiguration. Preserve operation evidence and remove only owned test resources. |

Prioritize RC-01, then RC-02/03/04. RC-05/06 are design/fixture acceptance questions
until an application/vendor declares a safe migration/return path; they are not
permission to roll back a production application.

## Evidence pack layout

Before: WFM/device build identities; deploymentId; original and target manifest
revisions; package/component/image digests; sanitized declared config; non-secret
marker digest; selected old audit record IDs and canonical record hashes.

During: request identity/target; acceptance response; adoption revision if supported;
component/application status transitions and timestamps; restart/partial-failure
information; no plaintext credentials or secret-store contents.

After: effective artifact/config identity; old audit rows retrievable; marker
intact according to the declared fixture policy; new activity appended; Collector
receipt for explicitly enabled app-health metrics; observed outcome associated
with the intended revision; normal scoped cleanup and restoration receipt.

Do not require an entire database file checksum to stay unchanged: WAL activity,
new audit events and normal metadata updates can change bytes while old records
remain intact. Check canonical pre-existing records instead. Do not require the
container ID to remain unchanged: an allowed restart/replacement can preserve
application state. State/rollback policy belongs to the app supplier/operator;
no agent should infer it from a version or from a generic volume mount.

## Relationship to existing Symphony PRs

- #92 is an implementation defect about delete/reinsert and manifest regression
  within the reference WFM. It must not become the normative lifecycle design.
- #93 addresses same-name application versions and incomplete-package refusal.
  It does not add an in-place reconfiguration API or validate rollback safety.
- #201 acceptance should remain portable across WFM/device suppliers; report
  implementation differences and declared capability without treating one
  reference-Sandbox result as Margo compliance.

## Submitted discussion offer — 2026-12-03

[Posted comment](https://github.com/margo/specification/issues/201#issuecomment-7367894577). Awaiting owner feedback; no implementation PR submitted.

Thanks, Armand. I can contribute a small application-supplier acceptance case to
#201, coordinated with #156: reconfigure an existing deployment without changing
the application version or signed artifacts, and verify that declared persistent
audit records remain readable.

In my earlier run the second same-name request created a separate deployment ID;
the old volume was removed only when I explicitly deleted the first deployment.
That was not an in-place reconfiguration result. I can turn the sequence into a
versioned before/after evidence fixture, including requested configuration, target
identity, adopted revision where supported, operation outcome and retained records.

Would an acceptance-case appendix be useful to the #201 SUP owner? I would keep
upgrade/rollback compatibility with the application supplier/operator and reuse
the read-receipt/status work rather than propose another API mechanism.

## Work queue

- [x] Offer posted on existing #201: https://github.com/margo/specification/issues/201#issuecomment-7367894577. Awaiting response.
- [ ] Confirm with the assigned owner which identity/status proposal revision and
  data-retention contract to target before adding normative text or schema fields.
- [ ] Build the RC-01 fixture using the existing audit/marker/OTLP surfaces, with
  operator-declared state and safe configuration bounds. No production device writes.
- [ ] On the weekend, use a supplier-declared supporting WFM/device pairing. If no
  pairing is available, label the acceptance case NOT RUN and retain the design
  contribution without inventing an end-to-end result.
- [ ] Extend to failure/offline/return-path cases only when capability and lab
  authorization are explicit. Submit a small SUP/documentation appendix after review.
