# Community development handoff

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
