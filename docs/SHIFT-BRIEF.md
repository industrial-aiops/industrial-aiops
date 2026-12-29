# Deterministic shift brief — local development candidate

`iaiops shift-brief --input INPUT.json --out /absolute/path/brief.html` composes
existing pure drift, data-quality, control-loop and alarm engines. No device,
model, network, tuning, confirmation or write-back call occurs. It is a replay
view, not a live readiness or operational approval. Shared CLI governance and an
explicit failed-audit gate apply before export. Local outputs are exclusive 0600
creations, capped at 8 MB, with input/output SHA-256 in the audit.

Input schema `iaiops.shift-input/v1` declares a timezone-aware `window` (up to 48h),
`declared_by` and `max_gap_s` (0..3600, exclusive zero). Up to 1000 rows per series,
eight loops and 1000 alarm events. See the synthetic
[`demo/process-drift/shift-input.json`](../demo/process-drift/shift-input.json).

- `drift`: the existing slow-drift contract plus explicit unit and operating
  condition. The frozen reference predates the observation. Statistical signals
  only describe the latest contiguous valid segment; this is not a historical
  event ledger. Missing/bad reference or monitoring evidence abstains.
- Data quality reuses `data_quality_scorecard` with the declared window end as
  its clock; never the rendering host's current time. A score is a heuristic
  data-trust score, not device health or a confidence probability.
- `loops`: each has id, declared PV/SP/OP refs and unit, timestamped good samples,
  plus `policy: {offset_band, op_min, op_max}` in the actual declared units.
  Incomplete window, bad/blind/non-numeric evidence or <8 rows abstains. Existing
  loop heuristic defaults for oscillation/saturation remain advisory, not tuning.
- `alarms`: `complete: true` explicitly declares the log covers this window;
  `events` have source, timezone-aware timestamp and ACTIVE/RTN/ACK state. An absent
  log remains missing, an explicitly complete empty log means no supplied events.
  Zero-span bursts cannot establish a load rate. Existing flood report metrics
  use their own documented event-span basis; the brief does not recalibrate them
  into a compliance finding or infer an alarm-management standard has been met.

HTML contains escaped source evidence, counts, result/abstention status,
reliability as evidence completeness, and **待人确认** on every section. Dot plots
avoid connecting across bad/gappy evidence; decimation is disclosed and complete
rows remain below. Loop plots show PV only; SP/OP are retained in the evidence.
Alarm plots count ACTIVE events per ten-minute bucket across the declared window.
No external assets/scripts are loaded. Optional top-level `narration` is excluded
from all deterministic rendering/hash inputs; no LLM is called or embedded.

The TEP adapter only supplies the declared simulation variable to drift/quality.
It does not invent SP, OP, MODE or alarm events: those sections say evidence is
missing. Raw/derived TEP data and its HTML remain in local `testdata/tep-v1/`.
The committed complete-composition example is entirely synthetic. Neither is
real plant evidence. P-A3 assessment ratios remain blocked on a real operator policy.
