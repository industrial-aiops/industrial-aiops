# Laboratory evidence worklist

## Local development (authorized)

- [x] Read existing capabilities and classify demo under MIT HLD §8.3 rules 1/2/4.
- [x] Record reusable components, added contract and separate customer gates before implementation.
- [x] Implement declared synthetic runs, evidence checks, HTML/JSON/ZIP and bounded replay.
- [x] Verify scientific-negative preservation, missing/stale/unknown evidence, context overlap, retries and malformed/tampered input.
- [x] Verify audit fail-closed, isolated state, no-clobber export and static checks; record actual receipts and CI separately.

Local result: 59 combined regressions passed (lab demo, base evidence bundle and
shift brief), Ruff lint/format and Bandit Medium+ passed. Eight synthetic attempts
exported and replayed; isolated audit chain verified. Remote CI/release/real-device
validation are independent. [Receipt](evidence/lab-evidence/synthetic-2026-12-26.json).

## Real customer validation (NOT RUN)

- [ ] Confirm an existing internal platform gap with workflow owner, IT/security and budget owner; buying is not assumed.
- [ ] Obtain authorized de-identified export, instrument/CDS version and authoritative run/identity/method/QC mapping.
- [ ] Have assay owner review scientific-negative versus technically invalid/unknown classifications; no labels invented by an agent.
- [ ] Validate input clock basis/freshness, raw evidence retention and environmental/IT event semantics on actual records.
- [ ] Agree review/identity/permissions expectations, including whether organizational evidence needs enterprise roadmap work.
- [ ] Run a 2–4 week read-only shadow window with defined denominators, effort metrics and human override review.
- [ ] Measure reuse on a second workflow/team and confirm willingness to pay versus their own implementation.
- [ ] Confirm permission before outreach or publishing any customer-specific material. No contact or submissions performed here.
