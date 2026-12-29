# Margo follow-up sweep — 2026-12-13

## Direct contributions

- [Symphony #92](https://github.com/margo/symphony/pull/92): open, no new maintainer comment since 2026-11-23. Posted a concise clarification of the concurrent delete/reinsert gap, linking the pinned test, distinguishing MemoryStateProvider/process-local locking from device/Redis/cross-replica evidence. [Reply receipt](https://github.com/margo/symphony/pull/92#issuecomment-7664137635).
- #92 rerun was attempted, not completed: Go 1.25.10 download from proxy.golang.org timed out; fetching pinned Sandbox `64d7a7433e304f1694b2f72d9bf3af288de5e368` also timed out. No fresh Go tests, race/vet pass or live-device result is claimed. Existing source checkouts were not overwritten; isolated-run preparation did not proceed. Retry the existing pinned runner when dependencies are available.
- [Symphony #93](https://github.com/margo/symphony/pull/93): open; last discussion is the 2026-11-24 exchange, not a new request. Exact two-version EasyCLI/NBI lab reproduction remains pending. No duplicate reply.
- [CTT #21](https://github.com/margo/conformance_test_toolkit/pull/21): open; latest comment remains our 1423179/local-test receipt. No additional edits requested after that response.
- CTT #16/#20 merged; #18 open and #19 closed. Sandbox #490/#491 remain open; #491 already reports its fix merged to development, not newly validated here. No new issue replies.

## Specification updates

- [#237](https://github.com/margo/specification/pull/237) merged 2026-12-08 into **pre-draft**, commit `eb955b9c1acf82934c8eee3e7be580af839f137f`. User-supplied parameter values precede defaults; unresolved parameters must be omitted, not materialized as null/type-empty values. Client application/carry-forward rules and an explicit empty map also need runtime verification. This is a spec update, not proof of implementation in deployed WFM/device software.
- [SUP #66](https://github.com/margo/specification-enhancements/pull/66) closed **without merge** on 2026-12-04. Maintainers plan successor SUPs in light of profiles/core separation/device-specific parameters/passthrough direction. Do not count the old proposal as accepted or implemented.
- [SUP #103 new discussion](https://github.com/margo/specification-enhancements/pull/103#issuecomment-7625670634), 2026-12-11: application-vendor motivation for composing optional services rather than publishing every combination. No direct request for our code changes; retain the existing named-volume/readiness questions and follow #168/core split.
- #238/#239 remain open; digest pinning is not adopted merely because the deployment specification repositories were split. #156/#201 have no new responses to our participation. Sandbox #518–#522 have no new comment requiring action.
- [Forum topic 43](https://discourse.margo.org/t/governed-mcp-based-ot-diagnostics-as-a-margo-edge-application-reference-feedback/43): last post is our 2026-12-03 clarification; no newer post as of this check. Specification #145 has no newer discussion reply requiring action.

## Next actions

Retry pinned #92 local validation; await #92/#21 re-review and #201 response. Preserve #93 lab reproduction, #237 parameter boundaries and state-retention acceptance as pending. No device isolation, workloads, PLCs or live lab configuration were changed. This sweep does not claim full-account discovery or continuous monitoring.
