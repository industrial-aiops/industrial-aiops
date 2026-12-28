# PR #295 review — 2026-12-26

Compared original head `3ac38dae` with main `dc0e92bf` (iaiops 0.37.0), then merged
main into the same feature branch without changing main or other worktrees.

| Original scope | Already present in main | Remaining value / action |
|---|---|---|
| Parent NDEATH refusal | #300, released since 0.35.0; external Tahu regression | Avoid a second core implementation; exercise device paths with an independent encoder |
| Historical/live validity | `test_sparkplug_historical_cache.py`, eight-case diagnostic demo | New Tahu-generated history preserves live value and original expiry |
| MQTT startup readiness | matching SUBACK in released 0.35.0 | Remove old tap startup sleep; verify PUBACK completion in harness |
| Full node decode, aliases, timestamps | existing Sparkplug and recorded broker frame tests | Keep independent Tahu API/protobuf encoder; pin all three source hashes |
| eKuiper quality/window pipeline | not shipped by later main changes | Retain dedicated processing-time smoke example; no duplicate connector/tool |
| Margo status notes | newer worklist/ledger and PR4 docs | Replace obsolete pending #20/#491 status; preserve dated evidence |

## Changes and completed checks

- Setup now targets released 0.37.0; original 0.34.0 evidence is left dated and intact.
- Add independently Tahu-encoded device Int32, Boolean, String and Double fixtures,
  alias-only DDATA, DDEATH/rebirth, parent death refusal, parent rebirth alias reset
  and historical data that cannot renew freshness.
- Six new offline cases and the existing decoder/tap matrix: **82 passed** locally.
  These use current checkout source, not an independently installed release wheel.
- Live harness checks upstream source hashes, bounds encoder runtime, removes the
  obsolete tap subscription sleep, and checks publish acknowledgement completion.

## Current live validation — 2026-12-28

Merged current main `53c2061`, resolving the older contribution/worklist/HLD/
verification snapshots in favor of current main. No later main feature is removed.
[Expanded live receipts](2026-12-28-pr295-live.md) close the scoped installed-wheel
runner gates: 11 Tahu checks with nine broker-delivered/PUBACK-acknowledged frames,
plus the eKuiper quality/window pipeline. The latter now proves source consumption
with a filtered probe and matching successful result SUBACK, replacing fixed sleep.
102 related offline regressions and changed Python Ruff/format/Bandit Medium+ pass.
The final #321 ledger/evidence is reconciled. Final head `553874c` passed all
eight selected CI jobs in run 52192896300, was reviewed and left Draft, then
merged into main as `d8192a3` on 28 December. #321 merged first as `a38ac01`.

## Follow-up validation, separate from this synthetic demo

- Broker restart/reconnect and actual Last Will delivery, broader scalar/DataSet/
  Bytes/Template boundaries, independent commercial EoN and broker comparisons.
- Explicit late/out-of-order event-time/watermark policy, TLS/auth and real meters.
  Current windows are processing-time windows. A carried source ISO timestamp is
  not event-time handling; silence produces no fabricated zero.
- No TCK, compatibility certification, physical-device or customer acceptance claim.

Current contribution states are generated from read-only GitHub API into the
[ledger](../COMMUNITY-CONTRIBUTIONS.md), with next actions in the registry/worklist.

## Full CI exposed an independent test-fixture dependency drift

Run [51930270927](https://github.com/industrial-aiops/industrial-aiops/actions/runs/51930270927)
failed in both Python gates: 5106 passed / 39 skipped, one existing Modbus E2E
failure. The dynamically installed server rejected `identity` before listening,
so all scan ports were refused. The newly added Tahu tests passed.

The E2E container now pins pymodbus 3.14.0, matching current `uv.lock`, and prints
its version. Upstream [API changes](https://pymodbus.readthedocs.io/en/latest/source/api_changes.html)
document removal of the server `identity` argument in 3.17. This fixes the fixture
baseline without changing product requirements or hiding a failed observation.
The actual package version in the failed container was not printed, so it is not
claimed here. Latest-3.x connector compatibility is a separate verification task.
Local Docker E2E remains unavailable; the next CI must run the real container case.
