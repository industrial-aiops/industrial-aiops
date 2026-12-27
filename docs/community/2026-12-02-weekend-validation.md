# Community validation queue — 2026-12-02

> Historical queue. Use the [27 December handoff](2026-12-27-validation-handoff.md)
> for current source pins. The old #93 conversion/name-collision test below is
> superseded; it is not a current fix or acceptance target. Remote lab access
> remains unconfirmed; local/API and normal CI execution are now authorized.

## Merge review — 2026-12-07

The operator requested review and merge to main. The local isolated review-gate
suite passed: **39 tests**, with `PYTHONPATH=src` and the existing iaiops Python
environment. Ruff lint/format and Bandit Medium+ checks passed for the community
scripts. PR CI is required before merge. These checks do not build/load the Fledge
plugin, run upstream patches or contact the Margo/SEAPATH lab; those acceptance
items and external submissions remain pending in the weekend queue.

All further tests are deferred to the weekend at the user's request. This is a
work queue, not an automation, runtime acceptance, certification or new upstream
submission. Original lab SSH endpoints were unreachable during the initial check;
do not reconnect, reset devices or change their watermark until access is restored.

## Development supplied after the test-deferral instruction

[Development handoff and per-direction commands](../../demo/community/README.md).
All five directions now have code/materials written for the scoped development
work. This status means implementation drafts are present, not that they compile
or pass tests. No new upstream patch or review reply was sent.

- Margo: `margo_atomic_review.py`, `margo_onboarding_review.py`, manifests and replies.
- Fledge: native capture plugin/CMake, `fledge_lab_feed.py`, `fledge_capture_review.py`.
- Sparkplug: validity replay example, README and contribution proposal.
- SEAPATH: pinned failure probe, freshness assessor and native unittest patch draft.
- OPC Foundation: two-call-site stream-length patch and multipart storage regression draft.
- Shared review-gate tests: `tests/test_community_review_tools.py` (39 passed on 2026-12-07; lab gates remain open).

## 1. Finish the Margo review loop

### Symphony #92 — bundle replacement concurrency

- [ ] Use the exact PR head `ea0170ab0509cfca00461f1a46f64da1e0108e10` and base
  `932ef320b6491da3ec484cf4aa2d69900dbb4445`, with Go 1.25.10 and the pinned
  Sandbox dependency `64d7a7433e304f1694b2f72d9bf3af288de5e368`. Keep original
  module files untouched; use a temporary modfile if the pseudo-version cannot resolve.
- [ ] Run `TestBundleReplacementNeverAppearsMissingToPoller` on original and fixed
  source: seed bundle version 5, gate replacement version 6 before its write, and
  call the real `ShouldReplaceBundle` concurrently. Original replacement can delete
  the row before commit; NotFound triggers initialization at version 1. The fix
  should let the poller read 5 until version 6 commits. This is a memory-provider
  concurrency fixture, not a full WFM/device or Redis deployment.
- [ ] Run the read/decode failure, concurrent initialization, late/conflicting
  write and synchronous-cache-callback regressions; then race repetitions and vet.
- [ ] Reply concisely with the exact timeline and test link. Keep process-local
  locking distinct from cross-replica fencing. Do not weaken device anti-rollback.

Suggested reply draft (not posted):

> The failing scenario is a concurrent poll during replacement, not the ordinary
> sequential rebuild. Seed version 5; start replacing it with version 6 and pause
> before the new write. The original path has already deleted the row, so the real
> ShouldReplaceBundle sees NotFound and initializes version 1. The gated regression
> reproduces this without a running device. With one Upsert, the poller sees version
> 5 until 6 commits. No device rollback guard is changed. The remaining tests cover
> failures and concurrent writers; coordination is within one WFM process.

### Symphony #93 — different versions, not duplicate import

- [ ] Pin PR head `316457f165e2628f7db0409e8dfa0a81f96c3d4b` and record original
  WFM/device builds, package digests and package list before any changes.
- [ ] Use EasyCLI package discovery to select two distinct versioned references.
  Confirm their parsed application ID/name match and versions/digests differ.
  Do not overwrite one mutable tag or accidentally import the same version twice.
- [ ] Record exact EasyCLI arguments, generated NBI request (sanitized), package
  IDs, onboarding states and the original displayName uniqueness error. Compare
  original versus candidate WFM without changing the signed application artifacts.
- [ ] Independently check PENDING/FAILED deployment refusal: HTTP 409, subsequent
  list succeeds, zero unexpected WFM restarts and no manifest/deployment writes.
- [ ] Restore original WFM and device configuration using normal operations;
  retain cleanup evidence. Return concise results to the existing PR, no duplicate PR.

The 2026-11-22 Linux and Sandbox receipts remain historical evidence. The local
2026-12-02 attempt stalled downloading dependencies; it did not produce a new
passing Margo test result and was stopped on the user's deferral instruction.

## 2. Fledge — actual notification service and loaded delivery plugin

- [ ] Restore a disposable Linux installation with core, notification service,
  threshold rule and a capture-only delivery plugin; pin every actual version.
  Fetch from verified official sources. Do not change the host Docker daemon to
  trust an insecure registry merely to follow old installation examples.
- [ ] Supply single-item values 87.3 and 91.7 above threshold 80, then 50.0 for a
  clear transition. Capture the actual loaded plugin's argument, with original
  reason/asset/timestamp and evaluation data. Extracted-function scaffolding is not
  this test. Record the actual nested field path rather than assuming one.
- [ ] Repeat with window aggregation and distinguish aggregate from source sample.
- [ ] Compare affected versus current service versions before proposing a runtime
  fix or claiming the upstream issue resolved. Keep only a concrete useful example
  or verified defect for contribution; preserve the existing #1748 review thread.

Initial setup observations: official archive HTTPS returned SSL EOF; the documented
HTTP endpoints returned 502. An isolated Ubuntu container's package-index update
exceeded its bounded setup attempt. No real Fledge plugin/service ran. The temporary
container was removed; these transport/setup results are not Fledge defects.

## 3. Sparkplug — data validity diagnostic example

- [ ] Review and rerun `scripts/community/sparkplug_validity_demo.py` under the
  current iaiops checkout. The operator-declared fixture expiry is 10 seconds.
- [ ] Replay BIRTH, current data, historical data, expiry, NDEATH, rebirth and
  removed/replaced metrics. Show readable versus refused observations explicitly.
- [ ] Add independent encoder/broker comparison before claiming interoperability;
  the initial eight cases use synthetic local protobufs and a controlled monotonic
  clock with the real decoder/cache engine. No broker, gateway or TCK claim.
- [ ] Prepare a small upstream diagnostic example after checking overlap with
  existing Tahu examples and #472. Missing/expired observations do not establish
  physical device failure, operating state or confirmed site semantics.

## 4. SEAPATH — failure and stale-observation evidence

Pinned source: [ansible b7bc456](https://github.com/seapath/ansible/tree/b7bc4567647105e99354eab5543ff43fb3cf30fa),
`roles/deploy_prometheus_exporters/files/lvm_textfile.py` and the role README/tests.

- [ ] Rerun `scripts/community/seapath_lvm_probe.py` against the pinned upstream
  script. It executes the actual script with a synthetic LVM executable/report,
  covering success, command failure, recovery and timeout. The initial four cases
  passed and removed earlier figures on failure; no defect is established.
- [ ] On a disposable SEAPATH host, verify timer failure/stoppage, output-file age
  and actual node_exporter scraping. An old success flag alone cannot establish
  current collection; set a human-reviewed freshness threshold appropriate to the
  real timer. Do not alter protection/control or production LVM storage.
- [ ] Consider a focused failure-path test/example contribution after checking
  maintainers' existing coverage; distinguish lab command fixtures from real LVM.

## 5. OPC Foundation — inspect current fixes before reporting

Pinned UA Cloud Library main: `327821e8859c5131b85de55f801f8eb4b0eba68f`.
Old issue #326 is closed. Existing `UploadValuesRequestTests` checks request-body
placement, and `UploadWithValues` covers a >74 KB escaped values payload and storage.
Do not submit the same query-string issue again.

- [ ] Run those existing tests on a private local instance; never upload trial
  models or experimental data to the public Cloud Library instance.
- [ ] Investigate the web `UploadController.UploadNodeset` stream conversion:
  `Encoding.UTF8.GetString(stream.GetBuffer())` uses capacity, not the used length.
  A separate .NET 10 expression probe produced NUL padding for small XML/JSON;
  the XML parser accepted it, while JsonDocument rejected the padded JSON. This is
  expression-level evidence, not a reproduced Cloud Library HTTP/storage failure.
- [ ] Compare multipart values handling and actual stored/read-back bytes through
  the private service before proposing ToArray/length-bounded conversion and tests.
  Inspect current upstream work and contribution guidance before any external report.

## Evidence boundary

Pre-deferral local receipts are under `docs/evidence/community/2026-12-02/`.
They do not close any of the unchecked service/platform gates above. New validation
and external replies remain deferred; no new upstream message was sent in this run.

## Weekend execution order for the newly written code

Runtime commands below were not executed while developing the new code after
deferral. Formatting, Ruff lint, whitespace review and Bandit Medium+ static
analysis were completed as development checks; they do not establish runtime acceptance.
Use the configured iaiops virtual environment and source hashes described in each
README. Keep the original-source failure separate from a setup/compile failure.

1. Run Ruff check/format check and Bandit Medium+ on the changed Python scripts;
   run `pytest -q tests/test_community_review_tools.py` and the existing Sparkplug
   cache regression tests. No synthetic test substitutes for a service/platform gate.
2. Prepare/execute the Margo original/fixed runner with Go 1.25.10, then the
   version-specific EasyCLI review in the restored lab. Inspect receipts before replying.
3. Build/load the Fledge plugin in Linux; configure the single-item threshold,
   feed the loopback HTTP south source, and check actual callbacks plus service logs.
   Repeat the independently declared aggregate/window case with fresh evidence files.
4. Apply the SEAPATH test-only patch to its pinned clean checkout, run native
   unittest, and review source-host freshness before any actual host-timer exercise.
5. Apply the OPC candidate to its pinned private checkout, compile and run the
   multipart and existing upload suites with an explicitly private test database.
6. Re-run independent encoder/broker Sparkplug comparisons; finalize only the
   evidence-backed upstream examples/patches. No certification or physical-health claim.
7. Refresh the contribution registry snapshot only after new results/PR states
   are verified. The registry's development candidates and dated snapshot are distinct.
