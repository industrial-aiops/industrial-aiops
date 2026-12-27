# Margo pinned rerun and current-target refresh — 27 December 2026

## Outcome and scope

The pinned Go 1.25.10 download completed from the normal Go distribution path
with verification enabled. The earlier 35-second availability timeout is resolved;
it was not a code defect. The existing PRs were updated by fast-forward pushes,
with no force push, duplicate PR or maintainer comment. Their descriptions now
contain current evidence. None of these PRs is merged upstream by this work.

| PR | Current head | Current target incorporated | Sandbox pin | Linux evidence |
|---|---|---|---|---|
| [Symphony #92](https://github.com/margo/symphony/pull/92) | `e6e1d402cac9f634f1fbc8f1765564955b1bc8c0` | development `dfc5693d71ed7907a272fd732f50d8f5de461682` | `d87507fd66b89d0c8d46e5159db53a47cf9f7384` | [52119806013](https://github.com/zw008/symphony/actions/runs/52119806013), formatting, race count=25 and vet passed |
| [Symphony #93](https://github.com/margo/symphony/pull/93) | `f33fae788516112ba4fdf14b272886c4fd397498` | main `383f44d939dc9e004cece2f21a2acb86e63f65cd` | `d87507fd66b89d0c8d46e5159db53a47cf9f7384` | [52119806807](https://github.com/zw008/symphony/actions/runs/52119806807), formatting, manager/vendor race count=1 and vet passed |
| [Sandbox #545](https://github.com/margo/sandbox/pull/545) | `59db798bf4d9c89cafa94061783a2b0aa8d80bb9` | main `d87507fd66b89d0c8d46e5159db53a47cf9f7384` | CLI uses local stubs | [52120714808](https://github.com/zw008/sandbox/actions/runs/52120714808), seven offline cases and shell checks passed |

These are contributor-fork Linux jobs, not upstream CI approval or live WFM/device
acceptance. The Symphony jobs use Go 1.25.10 on linux/amd64; Sandbox uses Python 3.12.
The local Symphony runs use the same Go version on macOS/arm64. Temporary modfiles select the exact dependency checkout;
committed module files retain the target branch's dependency declarations.

## #92: frozen control and current development

The existing `margo_atomic_review.py --execute` completed its frozen comparison:
original `932ef320b6491da3ec484cf4aa2d69900dbb4445`, candidate
`ea0170ab0509cfca00461f1a46f64da1e0108e10`, Sandbox
`64d7a7433e304f1694b2f72d9bf3af288de5e368`. Its receipt reports
`memory_provider_review_passed_not_live_device`: the original returned 1 with the
specific assertion **poller observed version 1 during replacement, want 5**;
the candidate case, whole-manager race count=25 and vet returned 0.

Current development renamed the model and rebuild method to `WorkloadTargetID`
and `rebuildTheBundleForWorkloadTarget`. Three merge conflicts were resolved by
preserving the current upstream files/models and reapplying the scoped atomicity
changes. Test fixtures follow the renamed model. No old API/model was restored.
The diff against development is seven files: implementation/tests/guide and one
focused workflow. The workflow pins the actual current Sandbox dependency.

An independent archive of unmodified current development, with only the adapted
regression fixture overlaid, reproduces the same exact version-1 assertion and
reports two deletes during replacement. The refreshed candidate passes the whole
manager suite with `-race -count=25` and vet locally and in the linked Linux job.
Read/decode failures, failed writes, late/conflicting versions, concurrent
initialization/rebuilds and synchronous callbacks remain covered.

The bounded locks still coordinate one WFM process. No Redis, multiple-replica
fencing, actual target or rollback-recovery acceptance is claimed. Device
anti-rollback protection and existing state/watermarks are not reset.

## #93: current-main refusal control

The current main merge changes workflow/release metadata and module dependencies;
the scoped readiness fix remains six files relative to main. Its focused workflow
now matches api/go.mod's Sandbox pin instead of retaining the older `3239ba39`.

An independent current-main archive with complete PENDING and FAILED fixtures
fails both **rejected packages must not create deployment rows** assertions.
The refreshed candidate passes manager/vendor suites with `-race -count=25` and
vet locally. Rejected cases leave deployment rows empty, unsupported profiles
retain BadRequest, and a ready package still creates a deployment.

The linked Linux job runs those suites with race count=1, not 25. Its manager and
vendor checks both pass. These tests exercise MemoryStateProvider and COA/vendor
response contracts; they do not claim an actual HTTP request to a running WFM or
a live device deployment. Conversion/name-collision work remains retired.

## Sandbox #545: current-main CLI control

The shell source in current main `d87507fd` is unchanged in the affected EasyCLI
path and still fails three of seven offline cases: interactive nonzero failure
returns zero, interactive zero-exit error reports success, and non-interactive
nonzero failure leaves a temporary file. The refreshed candidate incorporates
that main and passes all seven, Bash syntax and ShellCheck error-level checks.
A dedicated Linux/Python 3.12 workflow also passes all seven. Its diff against
main is limited to the shell fix, stdlib tests and focused workflow.

The existing PR branch/description are updated; #491 is not reopened. Maestro
and registry are local stubs, so this is not a live deployment, registry test or
upstream end-to-end acceptance. The actual WFM/device gate remains open.

## Local evidence identities

Full logs and archived controls remain in the operator's local workspace/temp
receipt directories. Only test outcomes and hashes are retained here; logs with
machine names and absolute local paths are not copied into the public repository.
An empty vet log is meaningful only alongside its captured successful exit code.

| Receipt/log | SHA-256 |
|---|---|
| #92 frozen original assertion | `52f0894a4137ea314a52dcc7d9800496c48fc6d973c80bded3c57cc10941ed43` |
| #92 current-development original assertion | `e84e5f427ebd0a3edeaabdd2c18649b50fdc6b0c7dcc96792a15fe6d925890d4` |
| #92 current candidate race count=25 | `bc5e9d1a4e820d46ad90314363a99cfa0c8a250c866133496124bcff453f14d4` |
| #93 current-main original refusal | `e7d2bcc14282ab5bff601aaf8c874a00140885653898bd13aa19aa055fa4c69c` |
| #93 current candidate manager/vendor race count=25 | `582d712fae759c0dc4e94a89e6614543d922d19dcb6457b7ad09ca568185cc32` |

## Remaining gates and ordering

- [x] Resolve pinned toolchain availability and complete #92 frozen original/fixed review.
- [x] Reconcile #92 with current development's workload-target model; repeat original control, candidate race/vet and Linux CI.
- [x] Reconcile #93 with current main and dependency pin; repeat original refusal, candidate race/vet and Linux CI.
- [x] Reconcile Sandbox #545 with current main; repeat three original failures/seven candidate passes and dedicated Linux CI.
- [ ] Maintainer review/acceptance of the existing #92/#93/#545 PRs; no upstream merge promise.
- [ ] Authorized real WFM/device refusal, runtime state/HTTP/restart checks and optional supported two-release onboarding.
- [ ] Actually loaded Fledge notification-service capture, single/window/clear cases and version comparison.

Proceed to the [actual Fledge capture kit](../../demo/community/fledge-capture/README.md).
Remote lab access remains unconfirmed; local Docker availability is a separate fact.
