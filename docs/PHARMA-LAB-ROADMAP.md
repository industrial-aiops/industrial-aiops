# Pharmaceutical and laboratory capability roadmap

Decision recorded 2026-12-27. This is an implementation/validation plan, not a
claim that the planned capabilities are released or accepted by a customer.

## Packaging decision: keep the current monorepo

Keep the existing `iaiops` package and `pharma` profile for now. Use short-lived
feature branches and merge accepted increments into main; do not maintain a
permanent pharma fork or create another release pipeline at this stage.

Three boundaries:

1. **Pharmaceutical manufacturing:** existing pharma edition for cleanrooms,
   water and declared process/environment evidence. Reuse existing connectors.
2. **Laboratory result evidence:** method-neutral run/attachment/retry contracts,
   offline checks and later bounded export adapters. Current implementation is
   a synthetic-only core evaluator plus `demo/lab-evidence` I/O, not a
   production CLI/MCP service or LIMS/QMS product.
   This work can serve labs beyond pharmaceutical manufacturing; do not hide all
   laboratory logic in `pharma_tools` or in the global brain tool menu.
3. **Organization-level workflow:** actual identities, multi-person review,
   cross-project permissions, retention and signed delivery remain enterprise
   concerns under HLD §8.3. Existing generic modules are not lab acceptance.

`iaiops-energy` differs: IEC-104, DNP3 and IEC-61850 introduce distinct protocol
libraries, including native/platform-specific dependencies, a separate namespace
and entry point. Current pharma uses BACnet/Modbus/HART/OPC-UA already in the base;
the synthetic lab demo adds no protocol, dependency or public tool. A new market
name alone is insufficient reason for an independent package.

## Current baseline and reuse

| Area | Already present | What it does not establish |
|---|---|---|
| Pharma edition | cleanroom pressure cascade/particles and water advisory checks, site-supplied limits | assay validity, batch release or certified quality decisions |
| Connectivity | BACnet, Modbus, HART-IP, OPC UA; other base protocols when explicitly selected | compatibility with every laboratory instrument or CDS |
| Analysis | missing/stale/quality handling, drift, alarms, deterministic briefs and declared relationships | a scientifically validated laboratory diagnosis |
| Evidence | audit, canonical JSON, bounded exports, replay patterns; PdM case/feedback references | verified sample identity, authenticated reviewers or long-term custody |
| Lab demo | eight synthetic attempts, separate labels/technical states, retries, HTML/JSON/ZIP and offline replay | a supported instrument parser, customer API or released laboratory package |
| Enterprise | existing generic approval, semantic signoff, evidence, retention and fleet modules | lab-specific adoption, authorized scientific review or validated deployment |

Source integration is tracked by [PR #309](https://github.com/industrial-aiops/industrial-aiops/pull/309).
Package version remains 0.37.0. Being on main does not put demo files in the
released wheel. [Exact lab contract](LAB-EVIDENCE.md).

## Ordered development queue

| ID | Work / proposed home | Acceptance before promotion | State |
|---|---|---|---|
| PH-0 | Freeze source-demo contract and review its baseline; `demo/lab-evidence/` | retain all eight attempts; preserve negatives; named gaps/unknowns; no automatic approval; audited export, bounded replay and static/regression checks | Local source review complete; integration via #309 |
| PH-1 | Harden method-neutral contract before productization; `iaiops/core/evaluation/lab_evidence/` | strict versioned input/errors, bounded traces/files, stable reason codes, clock basis, unknown-QC handling, declared identity/method consistency, retry graph and explicit unsupported states; golden and failure fixtures | Integrated on main through #310 (`e35087f`); source/CI accepted, real workflow NOT RUN |
| PH-2 | One authorized read-only export adapter; proposed connector-scoped laboratory-export module | choose actual vendor/CDS version and legal export interface; retain original bytes/hash and parser revision; map opaque project/run/sample/plate/well IDs only from authoritative records; malformed, partial and contradictory files cannot become complete | Planned; sample/access gate NOT RUN |
| PH-3 | Turn evidence into an operator product entry point; proposed bounded `iaiops lab evidence` CLI | PH-1/PH-2 accepted; audit failure refusal, path/size limits, no-clobber export and same-engine replay; released-package install test with documented fixtures | Planned; command does not currently exist |
| PH-4 | Connect one actual environment/IT observation source to one declared workflow | declared identities and timezone/clock uncertainty; known event coverage; temporal association separated from causation; missing data cannot mean equipment healthy or assay negative | Planned; no live connector pairing tested |
| PH-5 | Evaluate MCP exposure only after the CLI contract stabilizes | use shared engine and `@governed_tool`; enforce agent read/write paths, explicit profiles and menu limits; no implicit registration in all editions | Deferred; no lab MCP tool/profile today |
| PH-E | Customer-requested organization workflow; `iaiops-enterprise` after its roadmap entry | identify actual approvers/permissions/retention needs; classify each feature under §8.3; verify with a counterparty; do not move MIT checks/connectors into a license gate | Customer-gated; no enterprise change here |
| PH-S | Evaluate independent package/service | meet extraction gates below and record a new architecture decision | Deferred |

PH-1 is a pure, synthetic-only core evaluation module with a
[documented contract](LAB-EVIDENCE-CONTRACT.md). The
remaining proposed paths are design targets, not existing code. PH-1 can improve
synthetic contract coverage without hardware; PH-2 needs actual export evidence.
A file-only adapter may be tested without a connected device, but cannot claim
physical acquisition, instrument support or qualified scientific interpretation.
Do not add empty packages/profiles now to make the roadmap look implemented.

## Separate customer and field validation queue — NOT RUN

[Dedicated customer checklist](LAB-EVIDENCE-WORKLIST.md) remains authoritative.
None of the following can be completed by mock data or passing CI:

- Confirm a real gap versus both internal tooling and already-licensed ELN/LIMS/
  automation software, with a workflow owner and budget owner.
- Obtain permitted de-identified exports, exact instrument/CDS versions and an
  authoritative identity/method/QC mapping. No sequence/formulation is needed for
  an initial metadata-only pilot unless the actual use case requires it.
- Have the assay owner review supplied scientific labels, technical-invalid and
  unknown states. A supplied label or signature is not scientific proof.
- Verify actual clocks, freshness and event coverage; site environmental limits
  and relationship semantics stay human-declared.
- Use a read-only shadow pilot with complete denominators and review overrides.
  Measure evidence-preparation and investigation work; do not count necessary
  scientific replication or biological failure as avoidable technical rework.
- Test a second workflow/team for reuse, support burden and willingness to pay.
- Confirm data, publication and outreach permissions before real access or claims.

## Gates for a future independent package

Revisit extraction when there is a concrete reason rather than a branding goal:

1. Laboratory adapters have a genuinely independent SDK/native dependency,
   platform or installation burden that should remain optional for base users.
2. Accepted interface and test fixtures make the dependency on the base explicit;
   governance, audit and shared analysis are reused instead of copied.
3. A real workflow owner and actual export/instrument evidence establish useful
   scope, and there is a responsible maintainer and compatibility/release matrix.
4. Independent release/validation cadence or deployment/service isolation gives
   a demonstrable benefit that optional extras/modules cannot provide simply.
5. Packaging, licensing boundaries and separate CI/installation tests are written
   down. If it is a new public MCP service repository, configure its own glama.json
   with maintainer zw008 and keep tool governance intact.

A possible neutral working name is `iaiops-lab`; it is not reserved, published or
created. Decide whether a package, service, edition or merely an optional adapter
is appropriate at that time. Extraction must preserve MIT capabilities and the
enterprise boundary, and cannot be used to infer customer or standards approval.

## Next implementation slice

PH-1 source integration is complete through #310: strict neutral declarations,
stable code/path refusals, bounded traces/content and fixed golden/failure fixtures.
The [PH-2 adapter checklist](LAB-EXPORT-ADAPTER-CHECKLIST.md) is prepared; implement
a vendor format only after authorized samples and version information are available.
No customer outreach or production rollout is performed by this roadmap update.
