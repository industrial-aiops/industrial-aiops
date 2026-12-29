# CI scope, timing and dependency maintenance

This repository keeps one CI workflow and conservative routing. Source configuration merged through #312 as `2f04a0d`. Scheduled/full runs and
dependency updates are now configured on the default branch; the first actual
nightly and bot cycle have been observed: [execution receipt](community/2026-12-28-four-directions.md). No runtime package, device
policy, MCP registration or published version is changed.

## Scope policy

| Event or change | Selected checks |
|---|---|
| Prose-only PR | changed-prose checks plus existing README command/tool-count, version, verification-claim and brand contracts; routing/timing helper regressions |
| Any code, test, protocol, dependency, executable example, schema, workflow or unknown path | all existing full lanes on Python 3.11/3.12, integration services, dependency audit/SBOM, Margo schemas and immutable-host container |
| main push | full lanes, even for a documentation merge |
| Daily schedule / manual dispatch | full lanes |
| Empty/invalid comparison, missing history, rename, deletion, executable-mode change, symlink or submodule | full lanes |

The prose allowlist is deliberately small: root `README.md`, `README.zh-CN.md`,
`CHANGELOG.md`, `CONTRIBUTING.md`, and `.md` files under `docs/` except
`docs/evidence/`. Deployment/demo READMEs, skills/instructions, receipts and all
other file types remain full. Only additions/modifications of regular 100644
files qualify. An unrecognized path never silently reduces coverage.

The comparison is the **complete PR diff**, merge-base(base SHA, head SHA) to head,
not the last commit. A final documentation commit cannot hide an earlier code
change. Unrelated changes on an advancing base are excluded correctly. The
selector uses local Git objects and has no changed-file API pagination limit.
It does not use a third-party diff action or evaluate file names as shell code.

No module-specific test reduction is enabled yet. Collect real timings first,
then review a separate dependency/impact map before allowing that optimization.
Shared core/governance and unknown changes must retain full coverage.

## Required checks and honest reporting

The existing required check names remain unchanged:

- `gate (py3.11)` and `gate (py3.12)` always execute a scope-result guard.
- `integration contracts (linux, py3.12)` and `margo descriptor (schema-valid)`
  execute for full scope and are explicitly skipped for prose-only scope.

Both gate jobs use `always()` and depend on scope/documentation results. A failed,
cancelled, missing or unexpected scope result, or failed/skipped documentation
check in prose mode, makes the gates fail. Thus a successful skipped integration
job alone cannot allow a broken prose check through the current branch protection.
The additional `CI result` job always validates every selected lane, including
non-required dependency/container lanes. No branch-protection settings are changed.

There are no workflow-level path filters or `[skip ci]` conventions. The workflow
is created for every PR; required checks cannot become permanently Pending merely
because the entire workflow was filtered away. A green prose gate means the
selected documentation checks passed; protocol/runtime checks are **NOT RUN** for
that PR. It is not a claim of full product verification.

Existing live scaffolds, `IAIOPS_REQUIRE_LIVE` skip enforcement, second MCP client,
container and library-API checks remain intact for full scope. main/periodic full
checks provide a backstop; do not publish a release until its exact commit has
completed the full checks. The optimization does not add an automatic release
approval or alter the existing publishing workflows.

## What the prose checker does

`scripts/ci_policy.py docs` reads changed Markdown as UTF-8 Git objects, refuses
NUL/merge markers and documents above 2 MB, and checks newly added inline local
links/reference definitions for an existing target inside this repository. It
ignores fenced examples, external URLs and anchors. It never fetches external
links or runs shell commands from documentation. Historical untouched broken links
are not introduced as new blockers by this rollout. This is a bounded prose check,
not a complete Markdown parser or proof that every documented command works.

The existing README command/registry/version/claim tests still run using only the
locked base + development dependencies. No broker, native protocol library, npm
install or Docker container is started for prose-only PRs.

## Timing and retained evidence

- pytest prints the slowest 30 cases in base/integration runs and 10 in dedicated
  wire harnesses; the prose lane prints 15. All commands retain `-rs` skip reasons.
- Separate JUnit XML files retain outcomes and setup/call/teardown durations for
  base, BACnet, PROFINET, OPC-UA certificate and integration invocations.
- `scripts/ci_test_report.py` produces `timings.json` and a job-summary table of the
  slowest 30 cases. Skips/failures remain visible. It accepts only bounded local
  UTF-8 XML without DTD/entity declarations.
- `pytest-base-py3.11`, `pytest-base-py3.12`, `pytest-integration` and `pytest-docs`
  artifacts are kept for **14 days**. The report/upload steps run after failures;
  successful reporting never overrides a failing pytest command.
- Case-time totals are not workflow wall time. Compare run start/end separately
  to distinguish queue/setup/download time from test execution.

Historical baseline: [PR #310 run 52079157936](https://github.com/industrial-aiops/industrial-aiops/actions/runs/52079157936)
ran 2026-12-27 08:07:04–08:14:04 UTC (7 minutes end-to-end). Base pytest steps took
319 seconds on Python 3.11 and 324 on 3.12. Static checks took seconds, so removing
lint duplication alone would not address the main delay. The [prose smoke run](https://github.com/industrial-aiops/industrial-aiops/actions/runs/52092548972)
completed in **84 seconds** end-to-end, with 91 cases passed and four heavy lanes
explicitly skipped. This is one sample, not an all-PR performance guarantee.
An [intentional broken-link run](https://github.com/industrial-aiops/industrial-aiops/actions/runs/52092784161)
failed documentation, both existing required gates and the aggregate result as
expected. The temporary draft PR #311 is closed without merging. Full source
CI remains a separate check. [Retained rollout receipt](evidence/ci/2026-12-27/rollout.json),
[original prose timings](evidence/ci/2026-12-27/prose-timings.json).

## Full runs and dependency cadence

Daily full CI is scheduled at **02:17 UTC** (10:17 Asia/Shanghai). main pushes still
run full CI. Schedules/manual events have a separate concurrency group from PRs
and pushes; a new push does not cancel the daily dependency scan. Manual full
runs after default-branch integration:

```sh
gh workflow run ci.yml --ref main
gh run list --workflow ci.yml --limit 5
```

`.github/dependabot.yml` requests weekly Monday version checks:

- uv at 03:31 UTC: at most three open version PRs; pytest/Ruff and base utilities
  have separate minor/patch groups. Protocol SDKs, MCP, cryptography and major
  updates remain separate for review and full CI.
- GitHub Actions at 03:47 UTC: at most two open version PRs; minor/patch updates
  grouped, major changes separate.
- TypeScript MCP test client at 04:03 UTC: at most one open version PR.

No automatic merge, vulnerability ignore or SDK upper-bound widening is added.
Version-update scheduling does not establish that repository security alerts or
security updates are enabled; those settings are separate. Nightly dependency
vulnerability audit and existing release-time audit remain in place. Review
security fixes promptly rather than treating the weekly version batch as a delay.

Existing `uv.lock`/uv caches are reused. Base/full gate installs now use
`uv sync --locked` to reject manifest/lock drift instead of repairing a lock during
CI. Do not add separate permanent environments or product repositories just to
save a few seconds; first measure their maintenance cost.

## Follow-up worklist

- [x] Keep the original full lanes and required check names; add a conservative prose route.
- [x] Add routing/result failure regressions and existing documentation contracts.
- [x] Add slow-test output, JUnit summaries and 14-day evidence retention.
- [x] Configure daily/manual full runs and bounded weekly dependency batches.
- [x] Observe real GitHub prose success and intentional failure, retain receipts, and close the temporary probe without merging.
- [x] Review and integrate source configuration through #312 (`2f04a0d`); combined review with #310 passed 238 cases and demo replay.
- [ ] Collect at least ten prose/full runs; compare wall time, runner minutes, skips and failures.
- [x] Close the scoped native TDengine CI loader gap through #318; 25 integration cases pass with zero skips. Field/version acceptance remains separate: [record](TDENGINE-NATIVE-CI.md).
- [ ] Inspect the slowest cases for avoidable sleeps, polling or redundant setup before changing selection.
- [ ] Propose module-specific selection only with an explicit impact map and unknown-change fallback.
- [x] Observe schedule-event full run 52269929517 and Dependabot #313–#317; see [receipt](community/2026-12-28-four-directions.md).
- [ ] Consider requiring the aggregate `CI result` check in a separate branch-protection review; current names remain intact.

Sources: [required/skipped checks](https://docs.github.com/en/pull-requests/how-tos/merge-and-close-pull-requests/troubleshooting-required-status-checks),
[workflow schedule/dispatch](https://docs.github.com/en/actions/reference/workflows-and-actions/workflow-syntax),
[dependency grouping/cadence](https://docs.github.com/en/code-security/tutorials/secure-your-dependencies/optimizing-pr-creation-version-updates),
[supported ecosystems](https://docs.github.com/en/code-security/reference/supply-chain-security/supported-ecosystems-and-repositories).
