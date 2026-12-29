# Slow statistical drift — P-A1 (local development, unreleased)

`iaiops baseline drift --input demo/process-drift/input.json` and governed MCP
`slow_drift_analysis` use the same pure `core.brain.drift.slow_drift` engine.
Run from an installed development checkout; this command is not in the 0.36.0
release. CLI assessment requires an audit receipt before emitting the result.
No collector, model, device write, baseline persistence or external service is used.

The caller supplies an explicitly normal reference, then later monitoring samples
for the same declared tag, unit and operating regime. Rows use timezone-aware
`ts`, numeric `value`, and explicit `quality` (`good`, `ok`, or integer zero).
Unknown/bad quality, `blind: true`, invalid clocks/values or excess time gaps break
monitoring continuity. Input clocks must increase strictly; overlapping reference
and monitoring windows are rejected. The algorithm assesses only the latest
contiguous monitoring segment, not a complete historical event inventory.

The reference reuses normal-band learning, including recorded change boundaries.
Default minima: 100 reference rows spanning a day, then 30 contiguous monitoring
rows. Zero reference MAD, a later process change or insufficient data abstains.
Missing samples never mean the equipment is healthy. Each list is bounded to 5,000
rows and the robust slope window to 30 rows.

Tabular two-sided CUSUM and EWMA operate on residuals normalized by the frozen
reference median and 1.4826 × MAD. CUSUM defaults k=0.5/h=5; EWMA alpha=0.2 with
three-scale limits. Three consecutive agreeing CUSUM/EWMA signals plus an agreeing
Theil–Sen slope are required. These are exposed engineering parameters, not a
validated field false-alarm probability. The robust location/scale adaptation
and correlated industrial samples do not inherit textbook control-chart guarantees.

References for the statistical recurrences:
[NIST CUSUM](https://www.itl.nist.gov/div898/handbook/pmc/section3/pmc323.htm),
[NIST EWMA](https://www.itl.nist.gov/div898/handbook/pmc/section3/pmc324.htm).

A signal cites the frozen reference, policy, source window, last 20 usable samples,
first agreeing candidate timestamp and detection timestamp. Candidate start means
an observed statistical threshold crossing, not the true physical onset. Slope
is in supplied value units/second. ETA uses the latest value and robust slope
continued linearly toward an operator-supplied limit; it is not physical RUL.
`no_signal` means this rule did not fire, not normal equipment or zero risk.

The committed fixture is wholly synthetic (not TEP or plant data). It demonstrates
an in-band rising trend, with results in
[evidence](evidence/process/drift-2026-12-13/synthetic-result.json).
Local focused regression: 62 passed, including baseline compatibility, governance,
CLI/MCP equivalence, failed-audit refusal, bad/blind/unknown data, gaps, clock
ordering, thin/constant references, process changes and recovered isolated spikes.
Ruff lint/format and Bandit Medium+ passed on changed code. Full-suite/CI, field
accuracy and the TEP benchmark remain unverified; protocol verification levels do
not change. P-A1b follows after dataset licensing/source verification; no TEP data
was downloaded or redistributed here.
