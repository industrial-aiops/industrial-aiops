# Margo deployment readiness and CLI follow-up — 2026-12-17

## Symphony PR #93

[PR](https://github.com/margo/symphony/pull/93), refreshed head `fc7ef8d0e6c2be4cdca784628bd53ca43302efbd` (merge refresh `eb899f9`). Main baseline: `58f8bb114a69959ad367c3b437006ebc6e26d931`. Sandbox dependency: `3239ba39cc531f9171126b955818757e4b19e733`.

Main removed the Margo-to-Symphony conversion in #96. Removed superseded conversion-specific changes/tests and changed PR base from stale development to current main; six files remain relative to main. The focused CI dependency now matches current api/go.mod. Committed dependency files match main.

Remaining fix: reject packages not ONBOARDED or with missing package/application identity and description before logging/profile merging/state writes (409), reject unsupported/missing deployment profiles (400), and preserve COA error states through NBI. The positive ready-package path remains covered. Tests use an actual in-memory state provider; rejected cases must leave deployment rows empty.

Baseline reproduction overlays original main production files into the same test checkout, avoiding dependency/toolchain differences. Complete PENDING/FAILED package requests create deployment rows on original main and fail the no-write assertion. Invalid-identity fixtures also fail/panic or return the wrong error state. This is a local regression, not a live WFM crash claim.

Candidate validation: macOS/arm64, Go 1.26.4, manager and vendor packages pass race tests with `-count=25` and go vet. An uncommitted modfile supplies the local Sandbox replacement; no module-file change is part of the patch. [Focused fork Linux job](https://github.com/zw008/symphony/actions/runs/49995946192) passes with Go 1.25.10 and exact Sandbox checkout. Fork focused success is separate from upstream approval and legacy workflow statuses.

## Sandbox PR #545

[PR](https://github.com/margo/sandbox/pull/545), head `fa0e9cb42ae57347284dd7dbd15cb11c3cab9d0e`, based on main `3239ba39cc531f9171126b955818757e4b19e733`. This is a follow-up to closed #491, not a reopening.

Main already removed invented port overrides and detects zero-exit error text in non-interactive deployment. However, interactive mode still announces success for zero-exit WFM errors and returns zero after ordinary failures. Non-interactive mode exits under set-e before cleanup when apply returns nonzero.

The patch applies the existing failure-output check to interactive mode, returns failure without listing deployments, and guards both output assignments so cleanup runs under set-e. No new API error-format semantics are invented.

Seven offline tests cover both modes for success/zero-exit error/nonzero failure (including no success message, no deployment listing on failure and temporary-file cleanup), plus generated YAML without undeclared port overrides. Maestro and registry boundaries are local test stubs. Three cases fail against original main; all seven pass with the patch. `bash -n`, ShellCheck error-level analysis and whitespace checks pass.

Run: `python3 -m unittest discover -s scripts/tests -p test_deploy_errors.py` from the Sandbox checkout. To repeat original comparison, extract main's cli-instances.sh and set CLI_INSTANCES_SOURCE to that file; no remote systems are contacted.

[Posted maintainer update](https://github.com/margo/symphony/pull/93#issuecomment-7797928699).

## Pending external verification

SSH to the known test host 192.168.1.23 timed out. No live package onboarding/deployment, device changes, WFM container replacement or PLC writes were performed. Fresh latest-main two-release onboarding and actual NBI/device refusal checks remain pending; historical November results are not relabeled as current-source verification. Both upstream PRs await maintainer review.
