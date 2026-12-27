# Fledge notification cleanup fix — 28 December 2026

[Upstream notification-service PR #111](https://github.com/fledge-iot/fledge-service-notification/pull/111)
contains candidate `f77a356ad700ce2ed795409f6028e9cc707a6aa0`, based on current
`develop` `e0e8437`. Core remains `b6c427b` (reports 3.2.0); the official asset
plugin is `dabccdc` (reports 3.1.0). No product package/release changes.

## Finding and fix

The original service also aborted with the official asset delivery plugin: its
ninth disable/delete cycle completed, then the queued configuration worker fetched
the removed category and an exception pointer escaped `setupDeliveryExtra`.
The next create returned HTTP 500. This reproduces the earlier capture-plugin
failure without that plugin. Current source identities were checked against the
official repositories; this is a pinned current-develop pair, not a vendor claim
about supported released combinations.

An exception-only intermediate candidate still aborted through concurrent category
recreation. The final patch serializes API create/delete and queued reconfiguration,
remembers explicitly deleted names until explicit recreation, handles setup
exceptions and marks incomplete setup for cleanup. Deleted-name metadata is local
to the service process, with one entry per distinct deleted name until recreation
or restart. Delivery threads continue independently.

## Actual checks

| Check | Result |
|---|---|
| Original manager method control with new regressions | Both fail; compatible candidate header/runner retained for this method-level comparison |
| Candidate native suite | 112 tests pass in one bounded, unshuffled run |
| Candidate two focused regressions | 50 repetitions each pass, isolated in child processes |
| Full-service official asset plugin | 40 create/enable/disable/delete cycles pass; every list is empty |
| Full-service actual capture plugin | 10 additional cleanup cycles pass |
| Same deleted name recreated | Actual callback `triggered:87.3`, then `cleared:50`; deleted cleanly |
| Service continuity | Same worker PID 690 throughout the accepted service run |

[Public receipts and hashes](../evidence/fledge/cleanup-2026-12-28/summary.json)
retain original/intermediate failures, passing native output and original callback
bytes. Full scripts/logs remain in local
`testdata/community-validation-2026-12-28/fledge-cleanup-001`. HTTP south initially
rejected a follow-up sample missing its timestamp; the corrected, timestamped
request produced the recorded callbacks. That failed request is not counted as
accepted input.

Early native diagnostics exposed singleton contamination in the initial regression
fixture (corrected by child isolation) and a separate repeated-whole-suite stall in
`Queue`. Neither is counted as a passing stress result. The complete 112-case single
run and isolated focused 50-repeat run passed. Runtime sources were finalized with
formatting/access-control comments after compilation; no bit-reproducible binary
claim is made. The candidate binary SHA-256 is retained separately.

Upstream review/CI and other released version pairs remain pending. Fledge core
[#1748](https://github.com/fledge-iot/fledge/pull/1748) remains a separate optional
triggering-data documentation contribution. Parallel installation/jobserver and
physical/customer verification remain separate open work.
