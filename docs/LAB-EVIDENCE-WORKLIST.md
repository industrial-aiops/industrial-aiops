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
validation are independent. [Receipt](evidence/lab-evidence/synthetic-2026-12-27.json).

## Source integration / product development

- [x] Review [PR #309](https://github.com/industrial-aiops/industrial-aiops/pull/309): inspect scope, rerun 59 combined regressions and static checks, and independently replay the saved eight-attempt bundle. Original implementation has six passing CI jobs at e94c02ed.
- [x] Record [manufacturing/lab boundaries and packaging decision](PHARMA-LAB-ROADMAP.md): same monorepo, separate capabilities, short-lived feature branches.
- [x] PH-1 local development: isolate a pure synthetic-only core contract/evaluator; reject unsupported declarations with stable code/path errors; bound UTF-8 content, traces and JSON; commit golden/failure fixtures.
- [x] PH-1 source review/CI/integration: [PR #310](https://github.com/industrial-aiops/industrial-aiops/pull/310) merged as `e35087f` after six passing PR CI jobs and a 238-case combined-source review with #312; demo replay passed. This is not a release or real-customer acceptance.
- [ ] PH-2: obtain one authorized, versioned export sample and define a read-only adapter before vendor implementation. [Prepared sample/version/mapping checklist](LAB-EXPORT-ADAPTER-CHECKLIST.md); no parser yet.
- [ ] PH-3/PH-4: add a bounded audited CLI and one actual context pairing only after their documented gates.
- [ ] PH-5/PH-E/PH-S: assess MCP, organization workflow and package extraction separately; none implemented here.

PH-1 local result: 147 combined regressions (contract, demo, base bundle and shift
brief) pass; the original 59-case record above remains historical.
[Contract and boundaries](LAB-EVIDENCE-CONTRACT.md),
[PH-1 local receipt](evidence/lab-evidence/ph1-contract-2026-12-27.json).

Source integration does not publish a new wheel or validate a customer workflow.
All real customer tasks below remain unchanged and unchecked.

## Real customer validation (NOT RUN)

- [ ] Confirm an existing internal platform gap with workflow owner, IT/security and budget owner; buying is not assumed.
- [ ] Obtain authorized de-identified export, instrument/CDS version and authoritative run/identity/method/QC mapping.
- [ ] Have assay owner review scientific-negative versus technically invalid/unknown classifications; no labels invented by an agent.
- [ ] Validate input clock basis/freshness, raw evidence retention and environmental/IT event semantics on actual records.
- [ ] Agree review/identity/permissions expectations, including whether organizational evidence needs enterprise roadmap work.
- [ ] Run a 2–4 week read-only shadow window with defined denominators, effort metrics and human override review.
- [ ] Measure reuse on a second workflow/team and confirm willingness to pay versus their own implementation.
- [ ] Confirm permission before outreach or publishing any customer-specific material. No contact or submissions performed here.
