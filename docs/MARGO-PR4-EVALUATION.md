# Margo PR4 application-supplier evaluation

## Scope and pinned sources

Core: [v1.0.0-rc.4 / 21f6129](https://github.com/margo/specification/tree/21f612936f8a62517acd8bfcab96b98ae95df82d).
Compose: [v1.0.0-rc.4 / ae73f79](https://github.com/margo/deployment-specification-compose/tree/ae73f79bc459bede7393268164b61148fea81513).
The independent repository pins matter: current pre-draft/main may differ.

The production rc.3 release files remain historical/release inputs. PR4 adaptation
is delivered separately under `deploy/margo/pr4/`; package version
`0.37.0-pr4.1` identifies an evaluation, not an iaiops runtime/package release.
The runtime image is the unchanged official 0.37.0 factory index, digest-pinned.

## Difference assessment

| Area | Existing rc.3 delivery | PR4 evaluation / remaining gate |
|---|---|---|
| Deployment selection | `type: compose` | `key: margo.org/deployment/compose`; independent core and Compose pins |
| Placement | `deviceConstraints` in old model | `placementConstraints` uses profile match expressions; omitted in this minimal case, supplier must check real resources/architecture |
| Target naming | Device terminology | Workload Target; IDs and platform versions recorded per pairing |
| Compose property binding | Environment variable pointer | Still environment-variable names; this fixed offline fixture has no configurable/secret parameters |
| Parameters | rc.3 descriptor has defaults and unresolved secret placeholders | No unresolved/secret parameters; future configurable evaluation must test user/default/omit handling and no carry-forward/null placeholders |
| OCI packaging | Corrected rc.3 single tar+gzip layer | Types/annotations/one root remain; all config files included, no bind mounts/secret files/links; independent evaluation repository/tag |
| Startup | Existing wait/timeout properties | PR4 Compose requires running-state wait and recommends healthy-state wait; own healthcheck verifies evidence, vendor state reporting still needs testing |
| Identity and authorization | Previous Sandbox/MIAF evidence | PR4 WFM/Target platform responsibility; no claim of validating MIAF by checking this descriptor or image |
| Observability | Existing optional OTLP app metrics | Platform/container metrics differ from app audit counters; this no-network case emits no metrics; Collector endpoint injection/reception is a separate gate |
| Lifecycle | New deployment/delete evidence | Reconfiguration/upgrade/rollback require explicit platform support and retained-record acceptance (#201); restart is not an update |

## Delivered and pending

[PR #308](https://github.com/industrial-aiops/industrial-aiops/pull/308) tracks source
integration. Its implementation commit `ca6b139` passed all six repository CI jobs.
A separate source review rebuilt the delivery and matched the recorded tarball
SHA-256 and both OCI manifest digests. Source integration does not publish or
sign the evaluation artifacts and does not complete external platform acceptance.

See the [English standalone demo guide](../deploy/margo/pr4/README.md) and
[working queue](COMMUNITY-WORKLIST.md). The builder emits two OCI layouts plus a
delivery tarball and content hashes. It publishes nothing and does not sign the
new evaluation artifacts. Core LinkML validation has upstream positive/negative
controls; focused tests and a local container replay are reported separately.

This workload reuses the existing synthetic PdM evaluation/feedback runner against
the installed runtime. Fixture scripts are configs, not a replacement iaiops module.
It uses named isolated state, no network, no inbound ports, no LLM or plant access.
A scripted answer does not assert a real human diagnosis. The demonstration proves
only the observations its exported evidence supports.

Before a plugfest claim: resolve/verify destination OCI digests and signatures,
confirm target architectures/Compose config support and writable state, capture
actual vendor NBI/deployment results, and repeat on an independent WFM/Target pair.
Published OCI references, signature status, Collector receipt and full PR4/MIAF
interoperability must be recorded as pending until actually verified.
