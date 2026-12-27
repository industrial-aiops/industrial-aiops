# Synthetic laboratory evidence contract (PH-1)

Experimental MIT single-invocation evaluation under HLD §8.3 rules 1/2/4.
Implementation: `iaiops/core/evaluation/lab_evidence/`. Only author-declared
synthetic fixtures are accepted; the marker cannot prove the origin of data.
No instrument parser, acquisition interface, laboratory CLI/MCP tool, scientific
QC decision, approval workflow or new package release is supplied.

## Versioned input

The envelope schema is `iaiops.lab-fixture/v1`. All fields below are required
except `retest_of`; unknown fields are refused at every declaration level.
Identifiers are opaque author declarations, never inferred or resolved externally.
Strings used for declarations must contain non-whitespace text, be valid UTF-8,
and contain at most 512 Unicode code points. No URL or path in the payload is followed.

| Object | Fields and accepted values |
|---|---|
| Envelope | `schema`; `synthetic` exactly JSON `true`; `declared_by`; `qc_policy_revision`; integer `max_snapshot_age_s` in 1..86400 (booleans excluded); `runs` |
| Run | `run_id`, `sample_id`, `instrument_id`, `method_revision`; `start`, `end`, `snapshot_at`; boolean `clock_verified`; `scientific_outcome` in `positive/negative/inconclusive/not_measured`; `method_qc` in `accepted/rejected/not_provided`; `attachments`; `context_events` |
| Optional run link | `retest_of`: omitted, null, or a nonempty earlier `run_id` for the same declared sample; empty strings are refused |
| Attachment | `kind` in `raw_curve/result_export/method_record/qc_record`; `run_id`, `sample_id`, `method_revision`; embedded text `content`; lowercase 64-hex `sha256` |
| Context event | `id`, `observation`, `start`, `end`; IDs unique within one run |

Runs have unique IDs and stay in supplied order; none are removed or collapsed.
A retest must reference an already-listed predecessor and its declared start must
be at or after the predecessor's declared end. This rejects forward links and
cycles; it does not verify actual chronology or sample identity. Declared method
and instrument changes are retained without claiming equivalence. An unverified
clock anywhere in the retry ancestry makes the descendant evidence INDETERMINATE.

Timestamps require `YYYY-MM-DDTHH:MM:SS[.ffffff]` and `Z` or a numeric `±HH:MM`
offset. Naive/local dates, invalid calendar values and unknown offset `-00:00`
are refused. Valid offsets normalize for comparison. Each run/event has start < end.
`clock_verified` means only that the fixture author declares a common timeline for
the run, snapshot and its events; iaiops does not verify synchronization. Results
retain `clock_basis=declared_common_timeline_unverified` or `unknown`.

Snapshot age is run end minus snapshot time, never wall-clock time. Exactly the
age policy is accepted; older snapshots are gaps, later-than-end snapshots are
unknown. Event overlap uses half-open windows `[start,end)`, creates review only,
and is not asserted when the run's clock basis is unknown. Time overlap never
proves causation or scientific invalidity.

## Resource boundaries

| Resource | Inclusive limit |
|---|---|
| Input JSON bytes / canonical serialized fixture | 8,000,000 UTF-8 bytes each |
| JSON container nesting | 16 levels, including embedded JSON attachments |
| Run attempts | 1..100 |
| Attachments per run | 0..4, at most one per fixed kind |
| Embedded attachment | 262,144 UTF-8 bytes |
| All embedded attachment content | 4,000,000 UTF-8 bytes |
| Raw trace | 10,000 CSV records after the header (blank records count toward the bound) |
| Context events per run | 0..20 |
| Export/replay ZIP | 8,000,000 compressed and expanded bytes; exact five-entry inventory |

JSON decoding rejects duplicate keys, nonfinite numbers (including overflowed
exponents), invalid UTF-8 and excessive nesting. Callers decoding external JSON
must use `loads()` before `assess()`; a Python dictionary cannot retain duplicate
JSON keys. Canonical escaped size is bounded through incremental encoding.
These are fixture/demo bounds, not capacity claims for real instrument traces.

## Attachment evidence and result states

The synthetic trace header is exactly `elapsed_s,signal_au`, followed by finite
numeric pairs, a nonnegative first elapsed time and strictly increasing elapsed
times. Extra/missing columns, duplicate elapsed values and malformed CSV are gaps.
No peak fitting, units interpretation or scientific threshold is performed.

Other synthetic attachments are JSON objects containing only `run_id`, `sample_id`,
`method_revision` and `synthetic=true`. `result_export` additionally requires
`scientific_outcome`; `qc_record` additionally requires `method_qc` and
`qc_policy_revision`. Values and types must match the run/envelope declarations.
This narrow format is not a vendor/CDS compatibility claim.

Evidence reasons remain stable strings:

- `<kind>:missing/empty/hash_mismatch/identity_mismatch/method_revision_mismatch`.
- `<kind>:content_declaration_mismatch` for inconsistent/missing embedded declarations.
- `<kind>:unreadable_fixture_content` for malformed/unsupported CSV/JSON content.
- `snapshot_stale`; `supplied_method_qc_rejected`; `context_event_overlap`.
- `source_clock_unverified`, `retry_clock_basis_unverified`,
  `method_qc_not_provided`, `snapshot_after_run_end` for unknowns.

Technical status precedence is INDETERMINATE > GAPS > REVIEW_REQUIRED > COMPLETE;
all applicable reasons remain present even when a higher-precedence status wins.
Supplied scientific labels are retained as unverified declarations. Every row has
`human_review=PENDING`, `release_approval=NOT_GRANTED` and
`training_authorization=NOT_GRANTED`. Technical completeness grants none of these.

## Structured refusals

Malformed declarations, unsupported contract states and exceeded resource limits
refuse the entire assessment before audit/export. `ContractError` subclasses
`ValueError`; `as_dict()` returns, for example:

```json
{"schema":"iaiops.lab-contract-error/v1","code":"invalid_timestamp","path":"$.runs[0].start"}
```

The demo prints this under `error` on stderr and exits 2. Errors return the first
failure in deterministic validation order; they never include supplied values or
unknown field names. Parsing errors use the supplied document root path because
JSON has not yet been safely mapped to fields. These codes are the PH-1 catalog:

| Group | Codes |
|---|---|
| Decode | `invalid_json`, `invalid_utf8`, `duplicate_json_key`, `nonfinite_json_number`, `json_depth_limit`, `input_too_large` |
| Shape/type | `expected_object`, `required_field`, `unsupported_field`, `expected_list`, `list_limit`, `invalid_text`, `expected_text`, `expected_boolean` |
| Contract state | `unsupported_schema`, `synthetic_only`, `unsupported_value`, `invalid_snapshot_policy` |
| Identity/time | `duplicate_run`, `invalid_timestamp`, `invalid_window`, `invalid_retry_predecessor`, `retry_time_order`, `duplicate_event` |
| Attachment bounds | `duplicate_attachment_kind`, `invalid_sha256`, `attachment_bytes_limit`, `total_content_limit`, `trace_rows_limit` |

A missing **declaration field** refuses evaluation; a missing **evidence attachment**
produces a retained run with gaps. Damaged bounded attachment contents produce
gaps, while an oversized trace refuses evaluation. ZIP inventory, reproduction,
output-path and audit failures remain export/replay `ValueError`s, separate from
this input-contract error catalog.

## Regression and reproduction

[Committed golden output](../tests/fixtures/lab_evidence/expected.json) freezes all
eight synthetic attempts and their exact reasons/labels. It is based on the PH-0
baseline, with explicit instrument/clock-basis fields. [Failure fixtures](../tests/fixtures/lab_evidence/failures.json)
freeze code/path pairs; boundary tests add exact-limit and over-limit cases.

Bundle `evaluator_sha256` now hashes a named inventory of the demo wrapper,
contract, evaluator, API initializer and canonical-serialization source bytes.
Changing an imported evaluator therefore prevents silent replay. The manifest
remains unsigned; hashes establish reproduction, not authenticity or custody.
Old PH-0 bundles require their original source checkout (for example merge
`43569f51`), not silent re-evaluation with PH-1. Historical receipts are preserved.

[Run/test instructions](../demo/lab-evidence/README.md), [worklist](LAB-EVIDENCE-WORKLIST.md),
[next adapter gate](LAB-EXPORT-ADAPTER-CHECKLIST.md). Real customer validation is NOT RUN.
