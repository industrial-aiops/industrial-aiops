# Current community validation handoff — 27 December 2026

> Earlier preparation snapshot. [Completed Margo rerun and refreshed PR heads](2026-12-27-margo-rerun.md)
> supersede its toolchain-blocked/prepare-only status and old PR head pins below.

This supersedes the source selection in the 2 December weekend queue. Review
and local/CI work are authorized now; access to the external WFM/device lab is
still unconfirmed. No remote connection, deployment, device reset, state-volume
removal or upstream review reply was performed during this sweep.

## Source pins and feedback

Read-only GitHub PR and branch APIs were checked on 27 December. A PR's reported
base snapshot is recorded separately from the current branch head; do not infer
that it already incorporates all recent changes.

| Item | PR head | Target/base snapshot | Finding and next action |
|---|---|---|---|
| [Symphony #92](https://github.com/margo/symphony/pull/92) | `ea0170ab0509cfca00461f1a46f64da1e0108e10` | development / `dfc5693d71ed7907a272fd732f50d8f5de461682` | Open; maintainer's concurrent-poll question already answered. Repeat the frozen original/fixed test, then assess current-target integration separately. |
| [Symphony #93](https://github.com/margo/symphony/pull/93) | `fc7ef8d0e6c2be4cdca784628bd53ca43302efbd` | main / `58f8bb114a69959ad367c3b437006ebc6e26d931` | Open; conversion removal already acknowledged. Current scope is readiness and HTTP errors, not the old naming fix. |
| [Sandbox #545](https://github.com/margo/sandbox/pull/545) | `fa0e9cb42ae57347284dd7dbd15cb11c3cab9d0e` | main / `3239ba39cc531f9171126b955818757e4b19e733` | Open, no review comments. Seven offline regressions rerun successfully on 27 December. |
| [Fledge #1748](https://github.com/fledge-iot/fledge/pull/1748) | `db24d6e3602f64127ee82bdbd4b089c6683cabb2` | develop / `cf091f09fd456a767c155fc7474944dd9057c4c1` | Open, no comments/reviews; actual loaded plugin/service capture remains NOT RUN. |
| [Tahu #472](https://github.com/eclipse-tahu/tahu/pull/472) | `f9e3253e5b712a76c49f697b3f743853da41cdb7` | base snapshot `c19db8c926dcc8c1f28ad604a13d73d95f281323` | Open, no comments/reviews. Existing ECA success is tracked in the execution plan; no repeat signing or duplicate submission. |

Current branch API pins: Symphony main `383f44d939dc9e004cece2f21a2acb86e63f65cd`,
Sandbox main `d87507fd66b89d0c8d46e5159db53a47cf9f7384`, Fledge develop
`b6c427bf02dcbfce749c0c2a6a9eb7bdf73fa17a`, notification service develop
`e0e84373c5bbd2fab26c9a033c84c45812c1d260`. Recheck these before an actual lab run.
The Symphony main change since the #93 base affects workflows/release metadata and
module dependencies; no new readiness production-file change was listed in that
comparison. This is source inspection, not candidate compatibility acceptance.

## Margo sequence and evidence

1. **#92 frozen comparison.** The existing runner deliberately uses original
   `932ef320b6491da3ec484cf4aa2d69900dbb4445`, candidate `ea0170a`, Sandbox
   `64d7a7433e304f1694b2f72d9bf3af288de5e368`, and Go 1.25.10. Make sure the local
   clones contain those exact objects. A shallow clone missing the Sandbox object
   initially failed preparation on 27 December. Fetching the exact missing object
   into the local object database resolved it without changing the checkout;
   a fresh prepare-only run completed and retained four NOT RUN commands in
   `review.json`. Preparation is not the expected original version-1 regression.
   A bounded 35-second Go 1.25.10 availability
   attempt timed out before tests; no new Go passing result is claimed.
2. Use the existing [runner instructions](../../demo/community/margo/README.md)
   with a fresh output directory. Its default is prepare-only. `--execute` runs
   the original/fixed case, 25 manager-package race repetitions and vet. Retain
   `review.json` and logs. Only the exact poller version-1 assertion counts as the
   expected original failure; downloads/compilation errors stay BLOCKED.
3. **Current-target compatibility is separate.** Current Symphony main/development
   api/go.mod use Go 1.25.10 and Sandbox `d87507fd66b89d0c8d46e5159db53a47cf9f7384`.
   The frozen #92 candidate requires `64d7a743`; #93 candidate requires `3239ba39`.
   Never substitute a newer dependency and label it the original pinned run.
4. **#93 local refusal.** Repeat manager/vendor readiness and HTTP regressions on
   the exact candidate, then a disposable current-main integration. Complete
   PENDING/FAILED fixtures must return HTTP 409 before manifest/deployment writes;
   unsupported profiles return 400; a ready package remains deployable. Capture
   subsequent list success and unchanged deployment rows. Prior passing race/vet
   evidence in the [17 December record](2026-12-17-margo-readiness-cli.md) remains
   historical rather than a new current-main result.
5. **#545 offline check.** On the exact PR checkout, this was rerun successfully:

   ```sh
   python3 -m unittest discover -s scripts/tests -p test_deploy_errors.py
   ```

   Result: seven tests passed. Maestro/registry boundaries remain local stubs;
   no actual registry/WFM/device acceptance is implied.
6. **Authorized lab acceptance.** Record actual WFM/device versions, artifact
   digests, HTTP response/status and writes/restarts for refusal cases. Preserve
   existing state and anti-rollback watermarks. Two-release onboarding is optional
   compatibility coverage where supported; the retired conversion/name-collision
   behavior is no longer #93's fix. Restore only the isolated test deployment.

## Fledge actual-service recipe

Use the existing [native capture kit](../../demo/community/fledge-capture/README.md)
with installed real SDK headers/common-lib and a disposable Linux service. Do not
recreate an extracted-function harness and count it as a loaded plugin.

- Record actual core, notification service and threshold-rule package versions,
  source/image digests, installed capture binary hash and service load logs before
  feeding data. The notification service's pinned source above still matches the
  original probe, while current core develop has moved; install/build identities
  must be captured independently, not inferred from this table.
- Compile/install the capture plugin using the kit's CMake commands. Use a new
  private capture path and notification `iaiops-lab`; keep HTTP south on loopback.
- Single-item run: 50 → 87.3 → 50 → 91.7 → 50, threshold 80, clear delivery enabled;
  freeze expected callback shape before replay and retain the actual raw plugin
  arguments. HTTP ingest acceptance alone is insufficient.
- Window run: a new capture path, declared window size/average and full timestamped
  input sequence. Compare the aggregate separately; never label it a source sample.
- Run the existing callback checker with actual versions, original capture bytes,
  feed receipt and binary/load provenance. Capture failure/partial output remains
  failure; do not manufacture matching fields or rewrite expected values afterward.
- Disable/remove only the isolated notification/plugin and newly created assets.
  Full-service acceptance, old/new comparison and physical/customer checks stay
  unchecked until this recipe actually runs. Preserve the existing #1748 thread.

## Next decision

No new direct maintainer request requires a speculative code change or another
PR. Start with #92 pinned local execution once its toolchain/dependency are
available, then #93 current-target refusal and Fledge actual-service capture.
Remote lab access is not inferred from local Docker availability. Keep setup,
source/API, service runtime and physical/customer evidence as separate statuses.
