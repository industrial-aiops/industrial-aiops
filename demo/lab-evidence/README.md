# Laboratory result evidence delivery — synthetic offline demo

An operator-run source demo for a small component beside an existing laboratory
platform. It does not replace ELN/LIMS/CDS, operate instruments, fit real assay
curves, validate a method, authorize model training or release a scientific result.
No new MCP tool, protocol, dependency or published package version is added.

## Run

Use Python 3.11+ and this source branch/checkout. The demo is **not included in the
released iaiops 0.37.0 wheel**; installing the wheel alone does not supply these files.
POSIX shell, from the checkout root:

```sh
python3 -m venv .venv
.venv/bin/python -m pip install -e .
.venv/bin/python demo/lab-evidence/run_demo.py --out-dir /tmp/iaiops-lab-demo-001
.venv/bin/python demo/lab-evidence/run_demo.py --replay /tmp/iaiops-lab-demo-001/evidence.zip
```

Choose a **new** output directory on every export. Existing paths are refused.
No network, device, Docker, model, customer file or operator home state is used by
the demo. Dependency installation itself needs package access. The audit database
is explicitly isolated under the output directory.

Open `/tmp/iaiops-lab-demo-001/report.html`. Outputs:

- `report.html`: self-contained, inert human review table.
- `results.json`: all supplied scientific labels, independent evidence statuses,
  reason codes, original attempts/retest linkage, pending review and no release grants.
- `evidence.zip`: fixture input, results, HTML, local pre-export audit reference and
  unsigned inventory. Replay checks the archive, not the loose convenience copies.
- `isolated-audit.db`: actual base AuditEngine log; its chain is verified locally.

Expected replay: `{"reproduced": true, "attempts": 8}`. Export counts:
`COMPLETE=3`, `GAPS=2`, `REVIEW_REQUIRED=2`, `INDETERMINATE=1`.

## Eight explicit synthetic attempts

| Attempt | Supplied label / event | Evidence response |
|---|---|---|
| normal | positive | COMPLETE; still pending review |
| negative | negative | COMPLETE; negative preserved, no inferred failure |
| missing | not_measured / raw trace absent | GAPS; no scientific negative invented |
| stale | inconclusive / old snapshot | GAPS, snapshot_stale |
| context | inconclusive / simulated environment warning | REVIEW_REQUIRED; time overlap only |
| unknown | supplied negative / unknown clocks and QC | INDETERMINATE; supplied label retained as unverified |
| retry | positive / same sample as missing, new method version | original preserved, explicit retest_of |
| qc-rejected | supplied negative / supplied method QC rejection | REVIEW_REQUIRED; no automatic release |

The fixture is hand-authored synthetic data, not an actual experiment or a trained
classifier. Instrument IDs, QC, identity mapping and labels are unverified author
declarations. Contents are deliberately narrow synthetic CSV/JSON formats with
metadata consistency checks. They are not vendor file parsers or scientific QC.
Environmental overlap does not prove causation. A complete declared inventory
does not establish scientific validity, calibration or customer acceptance.

## Reproduction and negative-path checks

```sh
.venv/bin/python -m pip install -e . 'pytest>=8,<10'
.venv/bin/python -m pytest -q tests/test_lab_evidence_contract.py tests/test_lab_evidence_demo.py
```

Tests cover absent, empty, stale, mismatched, unreadable, contradictory and
nonfinite evidence; duplicate/unknown identities; retries; inert HTML; audit refusal;
no overwrite; archive bounds, hashes, source compatibility and recomputation.
The manifest is unsigned. An actor who replaces the whole input and inventory can
create a different reproducible bundle; this is not authenticity or chain of custody.
The wrapper, imported contract/evaluator/API and canonical-serialization source
bytes must all match to replay; a future version needs the
original source or an explicit migration, not silent reinterpretation.

## Reuse versus future work

Uses the existing base AuditEngine, canonical JSON serialization and output-path
validator. The pure, synthetic-only evaluator and contract now live under
`iaiops/core/evaluation/lab_evidence/`; the operator-run export/render wrapper stays
in `demo/`. This source increment is unreleased and adds no CLI/MCP registration. [Contract and capability map](../../docs/LAB-EVIDENCE.md).
Real customer export parsing, authoritative sample identity, method/QC review,
clock verification, actual instrument/ELN/LIMS/CDS access, scientific review,
organizational approval and ROI are separately [NOT RUN](../../docs/LAB-EVIDENCE-WORKLIST.md).
No upstream submission or standards conformance is claimed.


Source review and integration: [PR #309](https://github.com/industrial-aiops/industrial-aiops/pull/309).
The [pharmaceutical/laboratory roadmap](../../docs/PHARMA-LAB-ROADMAP.md) retains
this demo in the main repository. PH-1 contract hardening is tracked by
[PR #310](https://github.com/industrial-aiops/industrial-aiops/pull/310).
A supported laboratory CLI and real adapters remain planned; the released pharma
profile has no laboratory tool registration.

## Hardened fixture contract (PH-1)

[Fields, limits, clocks and error codes](../../docs/LAB-EVIDENCE-CONTRACT.md).
The input remains synthetic-only. Unknown declaration fields and malformed types
refuse evaluation with a stable error code and field path. Each attachment is
limited to 262,144 UTF-8 bytes, combined content to 4,000,000 bytes and each trace
to 10,000 CSV records. Unknown clocks/QC remain indeterminate; retests cannot
hide an unverified clock in their ancestry. Fixed golden/failure fixtures and
exact/over-limit regressions are committed.

Previous PH-0 bundles require the original source checkout (for example
`43569f51`); PH-1 will not silently reinterpret them. The original dated receipt
is retained separately. [First real-export adapter checklist](../../docs/LAB-EXPORT-ADAPTER-CHECKLIST.md):
authorized samples and actual vendor versions are still required before PH-2.
