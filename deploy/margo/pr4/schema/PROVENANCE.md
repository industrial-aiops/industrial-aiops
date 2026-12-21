# PR4 schema provenance

The schema, controls and LICENSE are unmodified files from margo/specification
v1.0.0-rc.4, commit 21f612936f8a62517acd8bfcab96b98ae95df82d.
Exact upstream paths and SHA-256 values are in sources.json. LICENSE retains the
upstream Open Web Foundation contribution notice; these files are not relicensed
under this repository's MIT license. Attribution: Margo specification contributors.

Compose supplemental requirements are pinned independently to
margo/deployment-specification-compose v1.0.0-rc.4,
ae73f79bc459bede7393268164b61148fea81513. Review its application-description.md,
application-registry.md and observability/collecting-workload-observability-data.md.
Core structural validation and our bounded package checks are not full Compose,
MIAF, platform interoperability or certification tests.

The scoped .gitattributes entries preserve upstream bytes and permit their
existing trailing whitespace only; SHA-256 tests still detect any content change.
