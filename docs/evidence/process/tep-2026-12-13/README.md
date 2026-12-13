# TEP V1 first bounded batch — 2026-12-13

Local source candidate, package metadata 0.36.0; unreleased. Raw files were
retrieved through official Dataverse file pages after the operator explicitly
accepted the displayed custom terms. They were then moved from Downloads into
workspace `testdata/tep-v1/`, outside all Git checkouts, at the operator's request.
No dataset arrays or derived TEP HTML are committed. Official MD5 and independently
computed SHA-256 are recorded in `download-receipts.json`.

`demo/process-drift/tep/frozen-policy.json` was recorded before held-out execution.
It selects exactly `xmeas_9`, normal training run 1, normal testing run 1, IDV13
testing run 1. Unit/field applicability remain unverified. The converter read
native official RData successfully using the pinned optional environment in
`converter-requirements.txt`; product dependencies remain unchanged.

Actual frozen evaluation: 192 assessment points, four abstentions (97.9167%
assessment coverage), one labelled event detected, zero false-alert episodes
across 54.05 scored normal hours. First new post-injection signal was **34020s
(9h27m) after injection**. This does **not** establish predictive early warning.
A single fault/channel/run cannot establish a general recall or false-alarm rate.
Do not tune this frozen policy based on this score and reuse the same holdout as
an independent acceptance test. Onset mapping uncertainty is 180s and assessment
stride is ten samples (30min). See `metrics.json` and the recipe for denominators.

Evidence bundle was reopened with matching engine fingerprints, verified file
inventory and recomputed evaluation. Deterministic HTML was compared byte-for-byte
with rendering the same input. TEP drift/quality sections have evidence; absent
alarm log and PV/SP/OP mapping remain `insufficient_data`, all **待人确认**.

Local reusable files:

- `testdata/tep-v1/{source.json,download-receipts.json,README.md}`
- three original `.RData` files, unchanged and outside Git;
- `results/dataset.json`, `evaluation.zip`, `shift-input.json`, `shift-brief.html`;
- local result logs, `artifact-index.json` and persisted `audit/` state.

All results are simulation/replay evidence. No hardware, field-data collection,
PLC write, formal certification, protocol-level promotion, CI or release occurred.
[Source/terms review](source-review.md), [recipe](../../../../demo/process-drift/tep/README.md),
[brief contract](../../../SHIFT-BRIEF.md).
