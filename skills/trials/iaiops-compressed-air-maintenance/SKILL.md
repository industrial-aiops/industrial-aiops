---
name: iaiops-compressed-air-maintenance
description: Compare compressed-air station operation before and after maintenance using exported local CSV or XLSX meter data, human-declared repair windows, and matched operating conditions. Use when asked to check a repair, compare before/after average kW, or determine whether a retest is needed from an offline export.
---

# 空压站维修前后核对

1. 让现场人员确认站点、计量边界、人工工况、时间偏移、维修开始和结束、复测起点及两个候选窗口。确认计量值是累计 kWh、区间 kWh、区间平均 kW 还是瞬时 kW。有压力、流量或机组状态数据时，取得人工声明的同工况容差或状态。数据格式和计量约定见 [输入与报告](references/input.md)。
2. 在授权的本地路径内用 `scripts/compare.py` 运行固定规则，保留源文件和维修声明。按采集时间从早到晚一对一匹配。计算、匹配和单位转换由脚本执行。模型可整理人工备注、解释缺口和转述报告。
3. 报告具体指标、前后值、共有比较时长、覆盖和限制。用来源文件、工作表和原始行引用结论。无可比时段标「无法比较」，缺维修后数据时加「待复测」。基线为零时省略百分比。观测到的平均功率差异只覆盖所配对时段，站点节电量待核实。

使用已安装 `iaiops` 的本地 Python 环境。数据和维修输入由基座的 agent 路径检查器限域。请操作者事先配置许可目录（`IAIOPS_AGENT_READ_DIRS`）或将源文件放入基座已允许的位置。Agent 使用标准输出，路径被拒时由操作者决定文件位置或目录许可。

操作者许可本 Skill 的 `assets` 绝对路径后，可从此 Skill 目录执行虚构样例：

```sh
python3 scripts/compare.py --data assets/matched.csv --maintenance assets/maintenance.json
python3 scripts/compare.py --data assets/examples.xlsx --sheet matched --maintenance assets/maintenance.json
```

XLSX 读取使用可选的 `openpyxl` 3.1。此流程仅分析人工提供的本地文件。
