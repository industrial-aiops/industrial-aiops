# First laboratory export adapter — PH-2 gate

Preparation only. No vendor format, authorized sample, customer integration or
instrument compatibility has been validated. No adapter is implemented. Keep the
customer validation tasks in [the worklist](LAB-EVIDENCE-WORKLIST.md) unchecked.

Before choosing a connector-scoped, read-only export adapter, record:

- [ ] Workflow owner, assay/method reviewer and a measurable gap versus internal
  tools or existing licensed ELN/LIMS/CDS. No purchasing preference assumed.
- [ ] Permission to use a de-identified export, allowed storage/retention and
  repository/publication restrictions. Keep raw customer files out of public Git.
- [ ] Instrument vendor/model, acquisition/CDS/ELN software and export-format
  versions, documentation license and supported export mechanism.
- [ ] Original immutable bytes and hashes, export revision, parser revision and
  explicit unsupported formats. Preserve raw records; avoid lossy normalization.
- [ ] Authoritative opaque project/run/sample/plate/well/instrument IDs and method
  revision. Document which IDs are absent; never infer biological identity.
- [ ] Supplied outcome/QC fields and who may interpret them. Map only approved
  declarations; unknown/contradictory values remain unknown or refuse parsing.
- [ ] Time zones, clock provenance, timestamp precision and retry relationships.
  Do not replace absent clocks with the current time or guess a local time zone.
- [ ] Bounded streaming/file strategy, permissions, read-only interface and no
  device/network access by default. Synthetic PH-1 caps need explicit review for
  real traces; raising a cap alone is not instrument support.
- [ ] De-identified golden export plus partial, malformed, duplicate-ID,
  contradictory, unknown-version and excessive-size fixtures. Separate parser
  correctness from the assay owner's scientific review.
- [ ] Comparison with original software, independent human mapping review and an
  acceptance denominator. A disconnected file test cannot establish acquisition,
  live instrument behavior, method validation, release approval or compliance.

If the sample gate is met, first write an adapter-specific contract and support
matrix, then map into an explicit next neutral schema. PH-1 accepts only synthetic
fixtures; do not label real exports `synthetic=true` to bypass that boundary.
The proposed `iaiops lab evidence` CLI, actual environmental pairing and MCP
exposure remain separately gated PH-3/PH-4/PH-5 work.
