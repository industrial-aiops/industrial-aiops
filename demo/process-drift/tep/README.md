# Frozen single-channel TEP evaluation (development candidate)

Source: Rieth, Amsel, Tran and Cook (2017), *Additional Tennessee Eastman Process
Simulation Data for Anomaly Detection Evaluation*, Harvard Dataverse V1,
[doi:10.7910/DVN/6C3JR1](https://doi.org/10.7910/DVN/6C3JR1).
Official terms are **Custom Dataset Terms**, including a public-domain copyright
dedication, disclaimer and no implied endorsement; do not relabel them CC0.
Review the current versioned terms before downloading. The converter neither
accepts terms nor downloads files. `source.json` pins the three official file DOIs
and MD5s; `file_receipt` checks these and computes SHA-256 from actual bytes.

The private **workspace** location registry is `testdata/tep-v1/location.json`,
outside every Git checkout. The operator subsequently moved raw files, frozen
source/environment and detailed reruns to a Linux lab VM to save Mac resources.
Only small metadata/HTML/evidence caches remain on the Mac. Do not stage data. The source
review and small result receipts are under `docs/evidence/process/tep-2026-12-13/`.
No public download credentials, dataset bytes or decoded sample arrays are committed.
Simulation quality is declared `good` by the adapter; the files do not provide
actual device quality flags. Bad/unknown-quality behavior is tested synthetically.

## Frozen recipe

`frozen-policy.json` declares `xmeas_9`, reference/evaluation run 1, thresholds and
assessment stride **before** held-out evaluation. This is an identifier-based
simulation experiment: physical unit and plant applicability remain unverified.
Do not infer a field tag, PV/SP/OP mapping, operating mode or physical cause from
this identifier. Never select a different channel/threshold after observing this
result and report it as the original held-out score. A revised policy is a new
exploratory experiment requiring an independent holdout for validation.

The optional converter environment used Python 3.14, pyreadr and pandas (versions
frozen in the evidence directory). It is separate from product dependencies.
Whole-file faulty RData decoding is memory intensive; the declared >=8192 MB
budget is an operator acknowledgement, not a RAM monitor or memory guarantee.
The first run used a 16 GB host with a declared 12000 MB budget.

From the development checkout, with the repository environment active:

```sh
# Resolve absolute output paths; CLI intentionally rejects '..' traversal.
TEP_DATA_DIR="$(cd ../testdata/tep-v1 && pwd)"
export PYTHONPATH="$PWD"
export IAIOPS_HOME="$TEP_DATA_DIR/audit"
# Use a separate converter interpreter with pinned pyreadr AND pandas installed.
/path/to/converter/python demo/process-drift/tep/prepare.py \
  --data-dir "$TEP_DATA_DIR" --out "$TEP_DATA_DIR/results/dataset.json" \
  --column xmeas_9 --unit 'dataset units; physical unit unverified' \
  --condition 'TEP V1 simulation; field applicability unverified' \
  --policy-revision tep-v1-xmeas9-run1-first-20261213 --memory-budget-mb 12000
iaiops baseline drift-evaluate --input "$TEP_DATA_DIR/results/dataset.json" \
  --out "$TEP_DATA_DIR/results/evaluation.zip"
iaiops baseline drift-replay --bundle "$TEP_DATA_DIR/results/evaluation.zip"
python demo/process-drift/tep/brief_input.py \
  --input "$TEP_DATA_DIR/results/dataset.json" --case IDV13 \
  --by 'Declared simulation recipe; no plant mapping confirmed' \
  --out "$TEP_DATA_DIR/results/shift-input.json"
iaiops shift-brief --input "$TEP_DATA_DIR/results/shift-input.json" \
  --out "$TEP_DATA_DIR/results/shift-brief.html"
```

Outputs are exclusive creations; for another run choose a fresh output directory.
Commands are local source candidates, not features of the released 0.36.0 wheel.

## Scoring limits

Training and testing groups are separate file DOI/run/fault identities. Labels
enter scoring only; the detector receives a frozen normal reference and prefixes
of one held-out series. Sample 1 is explicitly mapped to elapsed 0, then 180s
steps, on synthetic UTC clocks. The official 8h injection is mapped to 28800s;
first-row convention uncertainty is 180s. These are not real wall-clock times.

There are two cases (normal and IDV13), one channel/run each, not all 500 runs,
20 faults or 52 variables. An assessment occurs every ten samples and at the end;
this adds up to a 30-minute observation-grid delay. Event recall retains misses
and abstentions in its denominator. False-alert episodes are rising transitions
on this grid, not all internal crossings. A pre-onset active alert is not credited
as a detection merely because the fault later starts. Refusal does not prove a
signal cleared. Normal exposure counts only good, finite, covered intervals whose
ending assessment is available; rate and coverage are specific to this grid.

Report **post-injection detection delay**, never physical predictive lead or RUL.
Public simulation scores do not raise any connector/device verification level.
Bundle replay verifies pinned source fingerprints, inventory and recomputed
results; the inventory is unsigned and is not an authorship or provenance proof.
