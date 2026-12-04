# 输入与报告

## 计量数据

CSV 使用 UTF-8，XLSX 通过 `--sheet` 明确选择工作表。首行是唯一列名。日期存为带显式 UTC 偏移的 ISO 8601 文本，例如 `2026-12-01T08:00:00+08:00`。Excel 源表应保存数值和时间文本，决策列中的公式会使输入被拒，并报告工作表和原始行。请在源系统确认后导出为值。

| 列 | 含义 |
|---|---|
| `station`、`meter_boundary` | 人工确认的站点和单一计量边界 |
| `operating_state` | 人工确认的运行工况，如 `production` 或 `pressure_hold` |
| `start`、`end` | 区间的起止。累计和瞬时采样只使用 `start` |
| `value` | 由维修声明中的 `mode` 定义的非负计量值 |
| `pressure_bar` | 已转换至 bar 的压力 |
| `flow_m3_min` | 已转换至 m³/min 的流量。人工确认压力基准及流量参比条件一致 |
| `unit_state` | 人工定义的机组组合或状态文本 |

## 维修声明

[虚构的维修输入](../assets/maintenance.json) 展示 JSON 结构。先声明 `station`、`meter_boundary`、`operating_state`、`mode`、`pre_start`、`repair_start`、`repair_end`、`retest_start` 和 `post_end`，再看比较结果。可附人工 `maintenance_note`。窗口中的区间必须完整落在 `[pre_start, repair_start)` 或 `[retest_start, post_end)`，允许区间右端与窗口右端相等。维修中和维修后复测起点之前的时段被排除。时间比较在 UTC 中执行。

`tolerances` 可声明 `pressure_bar` 和 `flow_m3_min` 的绝对容差，同量纲且含边界。机组状态用 `match_unit_state: true` 声明精确匹配。对于已声明的目标工况，导出里有相应字段值时必须声明匹配规则。已启用约束的候选缺数据时排除该候选。未采集且未启用约束的字段在报告里列为限制。累计模式按开、闭两端都匹配对应值。

| `mode` | 确定性换算 |
|---|---|
| `interval_kwh` | 区间 kWh ÷ 区间小时，得区间平均 kW |
| `interval_average_kw` | 直接使用区间平均 kW |
| `cumulative_kwh` | 同一表的相邻表底差 ÷ 区间小时。须声明 `max_gap_minutes`。维修边界、超过最大间隔、任一端缺测或表读数下降时不差分。导出若另有已知复位事件或缺口，应在该点保留缺测记录，避免连续采样表面上掩盖中断 |
| `instantaneous_kw` | 输出无法比较。v0.1 未实现瞬时数据积分 |

区间重叠的记录一律排除。累计时间重复会排除涉及重复时间的差分，无法定位的本表采样时间会停用整条表底序列。计量缺失不插值。候选按 UTC 时间升序，以原始行号稳定排序。每个维修前候选匹配第一个满足约束且尚未占用的维修后候选。每对以两段时长的较小值作为双方共同权重，分别计算加权平均 kW。这是按区间平均值加权，并不估计某个较短子区间的实际电量。

## 输出

脚本输出 JSON 到标准输出。由操作者决定是否另存。数值字段以十进制字符串表示，单位见字段和公式。报告保留声明、被配对和排除的候选、尝试过且拒绝的配对、窗口时长、可用时长和共有比较时长。CSV 定位使用记录的起始物理行，XLSX 使用工作表行。候选 ID 使用原始行号，累计候选包含一对来源，排序不改变 ID。保留输入文件供复核换算及排除依据。

`decrease_observed` 和 `no_decrease_observed` 针对 `matched_average_power_kw`。差值按后值减前值。小于零表示该指标在配对窗口下降。脚本不判断下降是否显著或是否由维修导致。没有配对时为 `unable_to_compare`。本表在复测范围缺导出时，`retest_pending` 另标为真。虚构样例不提供现场节电证据。

三张 XLSX 工作表与同名 CSV 对应。运行 `python3 -m pytest scripts/test_compare.py` 可在已具备 `iaiops`、`pytest` 和 `openpyxl` 的本地环境复验样例。
