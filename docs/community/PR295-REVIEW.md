# PR #295 review — 2026-12-25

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

## Remaining validation / release gates

- Expanded live runner and unchanged eKuiper smoke on installed 0.37.0: **NOT RUN**.
  Docker daemon is unavailable in this session; old live receipts cannot establish
  this expanded runner's success. Use dedicated loopback lab only.
- Broker restart/reconnect and real Last Will delivery; wider scalar/DataSet/Bytes/
  Template boundary coverage; commercial EoN/broker comparison remain open.
- eKuiper source subscription readiness and reconnect, explicit late/out-of-order
  event-time/watermark policy, TLS/auth and physical meter acceptance remain open.
  Existing windows are processing-time windows. A source ISO timestamp is not
  proof of event-time handling; silence produces no fabricated zero.
- Keep #295 Draft. No release, upstream submission or Sparkplug Compatible claim.

Current contribution states are generated from read-only GitHub API into the
[ledger](../COMMUNITY-CONTRIBUTIONS.md), with next actions in the registry/worklist.
