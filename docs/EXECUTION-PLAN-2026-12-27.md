# Execution plan: 28 December 2026 – 10 January 2027

## Scan and IGEL execution update — 29 December

[#327](https://github.com/industrial-aiops/industrial-aiops/pull/327) merged the local acceptance drivers
and [reproduction steps](community/2026-12-29-local-acceptance.md) at `56cc8bbb`.
The FAT32 disk image reproduced an empty placeholder and an orphan temporary
file after interruption. Keep #281 and #284 in Draft until the receiving
importer, authorized equipment and physical media have been checked.
The two candidates passed 212 and 231 regressions respectively. The CLI handoff
also passed with the unpublished wheel installed separately.
IGEL source setup is refreshed to 0.37.0, with fresh macOS/Linux pip walkthroughs,
a default 90-second demo on each and 39 regressions after a fixture-only timeout
fix. Final full CI 52470592789 passed on #325 `d321e1e`; source merged as `6928942`.
The historical delivery link is synchronized and a fresh remote clone matches the
executed hashes. Both scan Drafts also passed their exact-head full CI; their
recorded main baseline is `2fc8e18`.
Keep actual API/capture/IGEL/physical/customer work as separate pending tasks.
[Current worklist](COMMUNITY-WORKLIST.md#scan-drafts-and-igel-refresh--2026-12-29).


## Four-direction execution update — 28 December

User authorized independent tasks to run concurrently in isolated worktrees.
Dependency #313–#316 are merged; hold #317 for actual EtherCAT acceptance.
Sparkplug #323 has 121 local passes and 11 candidate-wheel lifecycle passes;
full CI 52319586733 passes and main integration is `3120ca5`. Queue 50 passes; Fledge jobserver #1758 is submitted.
[OPC #329](https://github.com/OPCFoundation/UA-CloudLibrary/pull/329) merged
upstream as `a425a08` after the local HTTP and storage comparisons.
SEAPATH 835 unit cases and six real timer/exporter synthetic cases pass; retire the
old duplicate draft. Galaxy/Molecule/target and real-customer gates remain open.
Scheduled CI 52269929517 and the first dependency cycle are observed successes.
[Four-direction results](community/2026-12-28-four-directions.md) supersedes the older starting-position snapshots below.
Next queue: own runtime-evidence PR review → upstream review follow-ups → authorized
EtherCAT and field/released-version validation. Do not create a parallel product
fork or schedule a customer test without access.


Prepared 2026-12-27, Asia/Shanghai. This is a working allocation and dependency
plan, not a promise of completed tests, merged PRs, customer access or upstream
acceptance. Snapshot sources are the live GitHub PR/issue APIs and the current
roadmap/verification records. External actions and publication are not performed
by creating this plan.

## Capacity and ordering

Use one primary development task plus one short review/maintenance queue at a
time. Reserve 20% for review fixes, setup failures and changing availability.
Effort estimates are focused person-days, not elapsed waiting time. 1 January is
reserved as a buffer/review day; this is not an assumption about anyone's leave.

Retain the existing preference for concentrated weekend environment validation.
The 2–3 January and 9–10 January lab windows are **provisional**: access has not
been reconfirmed. Do not start remote deployment, reset a device or remove state
merely because a calendar slot exists. If access is unavailable, keep the item
NOT RUN, retain the setup failure and use its slot for offline preparation.
Normal PR CI remains separate from physical/customer acceptance.

Integration order: **#312 CI maintenance → #310 lab contract → future work**.
The initial planning branch started from #312. Both source PRs are now integrated
on main; the execution update below supersedes their original open snapshot.

## Community integration update — 28 December

#321 final head `9d18b6e` passed CI 52192782535 and merged as `a38ac01`.
#295 final head `553874c` passed CI 52192896300, left Draft and merged as `d8192a3`.
The scoped installed-wheel broker/Tahu/eKuiper and final-source Fledge cleanup gates
are complete; source remains iaiops 0.37.0 with no new publication. Their original
starting-position snapshots below are historical, not the current queue.
Fledge #111 has DCO SUCCESS and REVIEW_REQUIRED, with no new feedback; continue
upstream review, released-version, actual Last Will/reconnect/TLS/event-time and
physical/customer work separately. [Review and remaining gates](community/2026-12-28-merge-review.md).

## Execution update — 27 December

INT-1 is complete ahead of its target date: #312 merged as `2f04a0d`, then #310 as
`e35087f`. A separate combined-source review passed 238 regressions, repository
Ruff/format, actionlint/Bandit checks and replay of the saved eight-attempt demo.
CI-1 is also complete: #318 merged as `985c45c`; full run `52114523402`
passed eight selected jobs, and integration reports 25 passed / zero skipped,
including all four previously skipped TDengine native checks. The first real
Dependabot cycle produced #313–#317, all individually green at their reviewed
heads; they remain a separate review queue, not automatically merged. The first
scheduled nightly still needs observation.

COMP-1 is complete for the scoped source/API compatibility checks: Energy #36
merged as `cfbc1d9`, with published-base 0.37.0 Linux CI reporting 103 passed plus
all three protocol loopbacks passing the no-skip gate. Its local macOS receipt
remains 100 passed / three native skips. Other private compatibility receipts stay
in their owning repository. Physical equipment, customer/sample and field gates
remain open.

COM-1 preparation: [fresh source pins and current acceptance handoff](community/2026-12-27-validation-handoff.md).
The old #93 conversion/name-collision scenario is retired. The [subsequent actual
rerun](community/2026-12-27-margo-rerun.md) closes #92 frozen/current source controls
and #93 current-main refusal controls: both refreshed PR heads pass local race/vet
and contributor-fork Linux CI. Their existing PR descriptions now carry results.
The [subsequent Fledge actual-service synthetic run](community/2026-12-27-fledge-live.md)
passed four single-item and four window-average callbacks. Its cleanup/config-delete
finding and version controls remain open. Real WFM/device acceptance remains separate;
no lab SSH connection or separate maintainer comment was attempted.

The original target allocation below is retained for sequencing; completed work
is not delayed until its calendar date. This source increment includes the plan
previously pushed on `docs/two-week-plan-20261227`; no duplicate plan PR is needed.

## Original starting-position snapshot

| Item | Current evidence | Remaining gate |
|---|---|---|
| [#312](https://github.com/industrial-aiops/industrial-aiops/pull/312), `3c23ba6` | open, mergeable; eight selected CI jobs passed; prose probe 84 seconds; intentional broken link failed required gates | review/integration; first actual nightly and dependency-update cycle |
| [#310](https://github.com/industrial-aiops/industrial-aiops/pull/310), `006c34b` | open, mergeable; PH-1 implemented; 147 focused regressions and six CI jobs passed | source integration; no real export adapter/customer acceptance |
| [#295](https://github.com/industrial-aiops/industrial-aiops/pull/295), `8276fff` | Draft; refreshed 0.37.0 examples, 82 focused regressions and six CI jobs passed | expanded live broker/eKuiper validation; keep Draft until agreed gates close |
| [#281](https://github.com/industrial-aiops/industrial-aiops/pull/281) → [#284](https://github.com/industrial-aiops/industrial-aiops/pull/284) | stacked Drafts, scan-evidence code exists | reconcile current main; IA-06 importer, authorized device sample and actual no-hard-link medium; release hold remains |
| Repository issues | no open issues returned by the repository API at this snapshot | work is also tracked in PRs and owning worklists; an empty issue list does not mean no backlog |
| Main / release | main and origin/main at `43569f5`; iaiops 0.37.0 | #309 source demo is on main; #310/#312 are branch-only; no new release scheduled |

Do not reimplement PH-1 or previously shipped Sparkplug/cache/readiness fixes
because an older main checkbox still says planned. Branch implementation, main
integration, package release and runtime acceptance are different states.

## First week: close existing work and prepare the lab

| Target slot | ID / priority | Work and effort | Exit evidence / dependency |
|---|---|---|---|
| Mon 28 Dec | INT-1 / P0 | Review #312, then #310; reconcile active statuses. 0.5 day | integration decision and exact heads; if merged, observe resulting main CI; no publication implied |
| Mon PM–Tue 29 Dec | CI-1 / P1 | Diagnose native TDengine loading failure; inspect pinned vendor library/platform and prepare a bounded remedy only if justified. 0.5–1 day | preserve existing four skips; reproduce exact executable-stack loader error; candidate must not disable host protections; native Linux verification queued separately |
| Wed 30 Dec | COMP-1 / P1 | Prepare current-base compatibility checks and reconcile stale version/verification notes in each owning repository. 0.5–1 day | test plan pins published iaiops 0.37.0, Energy 0.2.1 and each owning checkout; native-library and customer tests remain separate; no release bump by assumption |
| Thu 31 Dec | COM-1 / P1 | Pin latest Margo #92/#93/#545 sources, review feedback and prepare one reproducible weekend run; prepare Fledge service/plugin recipe. 0.5–1 day | sanitized commands, expected original/fixed results, versions, artifacts and cleanup boundaries; no duplicate upstream submission |
| Fri 1 Jan | BUF-1 | Buffer, documentation/review fixes and check first CI cadence if #312 is integrated. Up to 0.5 day | real run IDs; do not count configuration as an observed scheduled run |
| Sat 2 Jan, provisional | LAB-M / P1 | Margo first: pinned #92 original/fixed concurrency/race/vet; #93 readiness refusal and latest WFM/device acceptance where supported. Up to 1 day | exact versions/digests, original versus candidate, HTTP/status/no-write evidence; record download/access failures; do not use obsolete conversion/name-collision work as current acceptance |
| Sun 3 Jan, provisional | LAB-F / P1 | Fledge core + notification service + actually loaded capture plugin. Up to 1 day | actual single/window/clear callback arguments and timestamps; no device write; extracted-function scaffolding is not this acceptance |

If Margo setup consumes the first weekend, move Fledge to the next lab slot
instead of running both partially and declaring either complete. CI-1/COMP-1
Linux/native acceptance may use remaining lab capacity; they are not guaranteed
extra full-day allocations on top of the two primary weekend tasks.

## Second week: use evidence before adding scope

| Target slot | ID / priority | Work and effort | Exit evidence / dependency |
|---|---|---|---|
| Mon 4 Jan | FIX-1 / P1 | Fix only concrete findings from the first weekend, update receipts and prepare concise upstream results. 0.5–1 day | failing/passing reproduction, scoped patch and relevant CI; external replies/submissions remain separately authorized |
| Tue–Wed 5–6 Jan | PH-2 / conditional P1 | One read-only laboratory export adapter, only if an authorized versioned sample, owner and identity/QC mapping exist. 1–2 days after gate, not a promised finish date | original bytes/hash, parser revision, unsupported/missing/contradictory fixtures and human mapping review; never relabel real data synthetic |
| Tue–Wed alternative | PREP-1 / P2 | If PH-2 is blocked, finish existing lab handoffs or one pinned OPC UA/SEAPATH reproduction preparation. Up to 1 day | keep research separate from runnable service/deployment evidence; do not open another permanent product branch |
| Thu 7 Jan | CI-2 / P1 | Review at least ten naturally occurring prose/full runs if available; inspect slow joint-traffic, Modbus E2E and MQTT-undo cases. 0.5 day | wall/runner/case-time comparison and skips; no artificial reruns to reach ten; no reduced observation window or module selection without evidence |
| Fri 8 Jan | GATE-1 | Review Draft acceptance, base compatibility and next-release scope. 0.5 day | separate ready source, pending lab evidence and blocked customer requirements; no automatic release date/version |
| Sat 9 Jan, provisional | LAB-S / P1 | #295 expanded pinned Tahu + broker/eKuiper runner on installed 0.37.0, or carry-over Margo/Fledge work. Up to 1 day | independent payloads, actual PUBACK/subscription readiness, gaps/history/lifecycle evidence; processing-time remains distinct from event-time; no TCK/certification claim |
| Sun 10 Jan, provisional | LAB-R | Remaining native/cross-package checks and results reconciliation. Up to 0.5–1 day | real receipts, correct NOT RUN gates, cleanup evidence and next fortnight decision |

The PH-2 sample gate has a **4 January review checkpoint**, not an authorization
deadline imposed on a customer. If unmet, keep adapter coding unscheduled. PH-3
CLI/PH-4 real context pairing wait for PH-1/PH-2 acceptance; PH-5 MCP and packaging
extraction remain deferred. Use the [pharma/lab roadmap](PHARMA-LAB-ROADMAP.md) and
sample checklist supplied by #310.

## External dependencies and hold queue

| Direction | Live status checked 27 Dec | Next bounded action; no acceptance date promised |
|---|---|---|
| [Symphony #92](https://github.com/margo/symphony/pull/92) / [#93](https://github.com/margo/symphony/pull/93), [Sandbox #545](https://github.com/margo/sandbox/pull/545) | all open; recent #92/#93 comments are already answered; #545 has no comments | read feedback twice weekly; pin fresh heads before reproduction; lab acceptance in LAB-M |
| [Tahu #472](https://github.com/eclipse-tahu/tahu/pull/472) | open; `eclipsefdn/eca=SUCCESS`, no review comments | await maintainer review; do not redo ECA or submit a duplicate timestamp fix |
| [Fledge #1748](https://github.com/fledge-iot/fledge/pull/1748) | open, no comments | LAB-F actual service/plugin capture, then evidence-backed contribution if requested |
| [PIVOT #2](https://github.com/fledge-power/fledgepower-pivot-model/issues/2) | open, existing one comment | wait for authoritative model/schema/API; lossless examples are not typed binding acceptance |
| [CTT #22](https://github.com/margo/conformance_test_toolkit/issues/22) | open, assigned to nitparihar | monitor scope with existing owner; do not assign ourselves all seven checks or a delivery date |
| Margo PR4 / Plugfest | local evaluation kit prepared; registry/signing and independent vendor pairing not accepted | identify a test partner and agreed registry/trust policy; organizers must confirm participation details before travel commitments |
| IGEL / AGNES | source integration points exist; API contract/sample not supplied in this review | when an authorized API example arrives, estimate a small read-only mapping/demo; no speculative connector or outbound message now |
| OPC Foundation / SEAPATH | drafts/research exist; full target runtime not accepted | one bounded service/freshness reproduction at a time, after current review loops |
| Scan evidence #281/#284 | Draft/release hold | obtain importer, authorized sample and removable/network-medium test; no dates for missing external inputs |
| Process P-A3 / pilot | real assessment policy and workflow owner still required | preserve existing simulation as simulation; no inferred operator formulas or promised business results |

## Completion and replanning rules

- [x] INT-1: review and merge #312 then #310; combined review passed 238 cases and demo replay; resulting main CI is tracked separately.
- [x] CI-1: #318 merged; independent Linux loader control and all four native CI cases passed.
- [x] COMP-1: published-base 0.37.0 compatibility receipts and owning-repository CI integrated; Energy #36 passed 103 Linux cases and all three protocol loopbacks.
- [x] COM-1 local increment: #92/#93 current-target adaptation, original controls, candidate race/vet and focused Linux CI; existing PR branches/descriptions updated.
- [x] LAB-F positive increment: real source-built service/plugin capture, four single-item and four window cases matched; synthetic input only.
- [ ] LAB-M/LAB-S: actual WFM/device and expanded independent broker/runtime gates remain open.
- [x] LAB-F cleanup/config-delete SIGABRT localized and fixed on pinned current-develop pair with official-plugin control; [cleanup fix and receipts](community/2026-12-28-fledge-cleanup.md).
- [ ] LAB-F: track upstream #111, released version-pair verification and independent parallel-install diagnosis.
- [ ] PH-2: start only after sample/version/ownership/mapping authorization is recorded.
- [ ] CI-2: collect ten organic runs; keep unknown changes on full CI.
- [ ] Replan on 4 Jan after lab access/results, and on 10 Jan after the second window.

For each task, record source/commit, owner, execution time, result/skip/blocker and
next action. If an external prerequisite slips, move its validation date and pull
an independent task forward; do not invent evidence or keep adding parallel
features. Private enterprise/customer work is tracked outside this public plan.
