# Synthetic laboratory-result evidence delivery — candidate contract

This demo checks declared technical evidence for one synthetic workflow. It does
not assess molecular activity, establish assay validity, certify compliance,
authorize training, or approve result/batch release. Every output awaits review.
No runtime device/model/remote service or customer data is used.

## Reuse and additions

| Capability | Existing foundation | New demo work / open validation |
|---|---|---|
| Audited offline invocation | AuditEngine, CLI-origin records, mandatory-audit pattern | isolated local demo export receipt; fail closed before ZIP on audit failure |
| Local reproduction files | canonical json_bytes, validate_output_path | bounded manifest, HTML, input, result, source fingerprints and replay |
| Missing is not healthy | existing data-quality/cache/brief design | lab-specific declared evidence contract; no guessed scientific labels |
| Case/feedback and source versions | PdM evaluation and immutable evidence patterns | preserve every attempt and explicit predecessor; no overwrite or auto confirmation |
| Environment/IT context | protocol and advisory analysis capabilities exist | synthetic event/time associations only; actual adapters and causal validation NOT RUN |
| Multi-person/long-term attestation | enterprise modules exist | future roadmap/partner review; no lab-specific implementation or signatures here |

## Input and checks

Versioned JSON embeds only synthetic attachments as text, with declared SHA-256,
run/sample/method identities, timestamps and bounded per-run expected file kinds.
Raw curves use a tiny synthetic CSV format; other fixture attachments use JSON
with declared identity/label/QC consistency checks. This is not an assay or vendor
file parser. No filesystem path or URL in the input is followed. Only four fixed file kinds
(raw_curve, result_export, method_record, qc_record) are supported in this fixture.
Identity mapping, QC policy revision, freshness bound and scientific labels are
fixture-author declarations, not facts inferred or verified by iaiops.

Separate technical statuses COMPLETE / GAPS / REVIEW_REQUIRED / INDETERMINATE
from supplied positive / negative / inconclusive / not_measured labels.
Unknown clocks/QC refuse completeness; stale snapshots, hash mismatch, wrong
identity or missing files remain named gaps. Context event overlap only triggers
review, never an asserted cause or invalidation. Retests keep original attempts;
missing predecessors, duplicate identities and forward/cyclic retry links refuse.
The authoritative run list is the denominator; absent files do not delete runs.

The unsigned ZIP contains input.json, results.json, report.html, audit-reference.json
and manifest.json. Replay bounds compressed/expanded size and entry count, rejects
duplicates, verifies exact inventory/bytes/hashes and evaluator source hashes, and
recomputes results/HTML. It checks reproducibility and tamper detection relative
to the included unsigned inventory, not authenticity or custody. Audit references
are historical local receipts; replay does not establish a human approval.

## Product boundary

Single-call checks, connector and edition work belong in MIT. Organization-level
identity, multi-party review, permissions and retention belong in enterprise only
after HLD §8.3 classification and a target roadmap entry. Existing LIMS/QMS scope
is unchanged; any real external interface needs an explicit architecture decision.

## Packaging and next phases

[Pharmaceutical/laboratory roadmap](PHARMA-LAB-ROADMAP.md) keeps the existing pharma
manufacturing edition and the laboratory-evidence capability in the same monorepo.
PH-1 puts the pure, synthetic-only contract and evaluator in
`iaiops/core/evaluation/lab_evidence/`; export/render/replay stay in `demo/`.
[Contract hardening](LAB-EVIDENCE-CONTRACT.md) precedes a supported product CLI; real adapters need authorized versioned samples.
No permanent product branch or independent package is created at this stage.

## Acceptance and limits

Synthetic local verification is separate from CI, released wheel, real instrument,
LIMS/CDS integration, human method review, ROI and willingness to pay.
See [worklist](LAB-EVIDENCE-WORKLIST.md) and [demo instructions](../demo/lab-evidence/README.md).
