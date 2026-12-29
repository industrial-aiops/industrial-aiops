# Community merge review — 28 December 2026

Both requested PRs passed exact-head review and were merged into main in order.

| PR | Reviewed head | Full CI | Merge commit |
|---|---|---|---|
| [#321](https://github.com/industrial-aiops/industrial-aiops/pull/321) | `9d18b6e463dc691c5027b2a3e92a28bb668cdd5f` | [52192782535](https://github.com/industrial-aiops/industrial-aiops/actions/runs/52192782535) | `a38ac019b59e647a0b0678eb85ea9d9637b882c1` |
| [#295](https://github.com/industrial-aiops/industrial-aiops/pull/295) | `553874cfe964468c86503c8780b51e87df1b0489` | [52192896300](https://github.com/industrial-aiops/industrial-aiops/actions/runs/52192896300) | `d8192a3435a1ddaefc7ba5377d6028b0d951bc30` |

Each run passed eight selected CI jobs; the prose-only Documentation checks job
was skipped by the full route. #295 already contained the exact #321 head, so
merging #321 first introduced no unreviewed source into #295. The draft was marked
ready only after current CI and review, then merged with a matching-head guard.

Review found no blocking issue. It checked the example/fixture changes against
current main and independently replayed every declared public artifact/script hash,
the 112-case native test XML, 40 stock and ten rule-update/direct-delete receipts,
the nine broker-delivered Tahu payload hashes and the eKuiper count-three/sum-60
result. Existing raw failure-log whitespace remains byte-for-byte unchanged;
source/prose whitespace review excludes those immutable evidence files. No live
services, physical tests or hardware acceptance were rerun by this merge review.

The contribution ledger, active worklist, roadmap, verification and execution
records now distinguish merged source from remaining validation. The structured
registry/snapshot refresh targets only #295, #321 and Fledge #111. Other records
and the old global snapshot dates remain historical. Package metadata still
reports iaiops 0.37.0; these merges are not a new package publication.

## Fledge notification-service #111

[Upstream #111](https://github.com/fledge-iot/fledge-service-notification/pull/111)
is still open at `d0c29eef6037f55225fa40f7ca2c1440d05cf5a5`, targeting develop
`e0e8437`. DCO is SUCCESS, the PR is MERGEABLE, and the review decision is
REVIEW_REQUIRED. The reported BLOCKED merge state reflects required maintainer
review; there are no new comments, reviews or inline change requests in this
check. No new upstream message or source patch is needed on that evidence.

Own #321 merging does not merge or certify that external fix. Continue tracking
maintainer review, released core/service combinations and the separately recorded
parallel-install/repeated-Queue investigations. The native 112/50-repeat and
40-stock/10-capture/10-child-update cleanup results remain synthetic current-source
receipts, not physical-device or released-version-matrix validation.

## Remaining acceptance

- Sparkplug broker restart/reconnect and actual Last Will; broader payloads,
  independent commercial EoN/broker comparisons and any TCK/Compatible work.
- Explicit event-time/watermark policy, TLS/auth and real meter/device cases.
  Current eKuiper windows are processing-time.
- Authorized WFM/device, released-version and customer validation remain with
  their owning tasks; no empty or unavailable observation becomes a pass.
