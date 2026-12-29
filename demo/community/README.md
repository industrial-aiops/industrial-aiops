# Community development handoff

## Current validation — 27 December 2026

[Margo current-target controls and fork CI](../../docs/community/2026-12-27-margo-rerun.md)
and [Fledge actual-service synthetic captures](../../docs/community/2026-12-27-fledge-live.md)
now supersede the earlier unexecuted status for those scoped cases. Real WFM/device,
Fledge lifecycle/version controls and other directions retain their explicit gates.
The dated development snapshots below remain historical.

## Merge review — 2026-12-07

The operator requested review and merge to main. The local isolated review-gate
suite passed: **39 tests**, with `PYTHONPATH=src` and the existing iaiops Python
environment. Ruff lint/format and Bandit Medium+ checks passed for the community
scripts. PR CI is required before merge. These checks do not build/load the Fledge
plugin, run upstream patches or contact the Margo/SEAPATH lab; those acceptance
items and external submissions remain pending in the weekend queue.

Development written on 2026-12-02. All new tests, builds and lab execution are
**deferred to the weekend** by the operator. These files are reviewable development
artifacts, not passing acceptance or completed upstream contributions.

| Direction | Development supplied | Weekend gate |
|---|---|---|
| [Margo](margo/README.md) | Original/fixed #92 runner, guarded two-version EasyCLI review runner, reply drafts | Compile/race/vet and actual original/candidate WFM reproduction |
| [Fledge](fledge-capture/README.md) | Native delivery capture plugin, Linux build recipe, loopback HTTP feeder, ordered callback checker | Build, install/load real plugin, single-item and window capture |
| [Sparkplug](sparkplug/README.md) | Eight-case validity diagnostic example and community proposal | Re-review local replay, independent encoder/broker comparison |
| [SEAPATH](seapath/README.md) | Pinned failure probe, source-host freshness assessor, upstream failure-test patch draft | Run native tests, actual timer/file-age/node_exporter checks |
| [OPC Foundation](opc-upload/README.md) | Multipart stream-length candidate patch with a real web-upload regression draft | Apply/build and prove stored values through private service |

No production connectors, governance policy, device writes, model dependency or
package version changed. No patch is submitted upstream by this handoff. Fixture
expiry/age thresholds are declared by the operator and do not establish site
semantics. Keep unknown/expired observations distinct from equipment failure.

The top-level [weekend queue](../../docs/community/2026-12-02-weekend-validation.md)
contains historical receipts and validation boundaries. New tool tests are in
`tests/test_community_review_tools.py`; run them with the repository's configured
pytest environment on the weekend. Formatting, Ruff lint, whitespace review and Bandit Medium+ static analysis
were completed during development. No new runtime tests, plugin builds or lab
requests were executed after the deferral instruction. Static checks are not
test validation. Do not push merely to start automatic CI before that window.


## Development completion review — 2026-12-03

- [x] Margo original/fixed review runner and guarded EasyCLI two-version runner.
- [x] Setup/command-failure receipts, nonzero failure exit and actual registry-route check.
- [x] Native Fledge plugin, Linux build/install recipe, synthetic feeder and callback checker.
- [x] Fledge write/fsync failure handling, byte-preserving capture and bounded output.
- [x] Sparkplug validity example and proposed community explanation.
- [x] SEAPATH pinned probe, source-host freshness tool and upstream failure-test draft.
- [x] OPC candidate conversion patch and actual multipart-storage regression draft.
- [x] English runbooks, source pins, fixture templates, reply drafts and regression-test code.
- [ ] Runtime tests, native builds, lab acceptance, CI and upstream submission: weekend.

Checked boxes mean source/materials have been authored and reviewed; they do not
mean runtime acceptance. The unchecked weekend gate remains separate from development.
