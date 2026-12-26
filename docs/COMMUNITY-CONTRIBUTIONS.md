# 社区贡献与 PR 跟踪台账

最后核对：2026-12-26 17:41:54（Asia/Shanghai）。

只读 GitHub API 快照；不是实时状态，也不是账号全部活动清单。
合并按 merged_at 判断，closed 不自动算合并；自身 PR、他人承接 PR、
上游 issue/comment 与未外投草稿分开记录。没有把已提交等同于社区认可或认证。

重要更正：zw008 已有 Tahu #472、Margo CTT #16/#20 等外部提交。
此前本聊天中“尚未向外部提交”的概括不完整，应以本台账核对结果为准。

## 本人提交的上游 PR

| 项目与记录 | 内容 | 当前状态 | 参与身份 | 下一步 |
|---|---|---|---|---|
| [margo/conformance_test_toolkit #16](https://github.com/margo/conformance_test_toolkit/pull/16) | CTT 报告记录应用包来源 | merged | author; GitHub 作者 zw008 | 已合入 dev；通过 #17 跟踪 main 的承接 |
| [margo/conformance_test_toolkit #20](https://github.com/margo/conformance_test_toolkit/pull/20) | 修复 Compose OTEL 参数插值和默认值解析 | merged | author; GitHub 作者 zw008 | 固定新提交重跑 CTT，不改写历史失败结果 |
| [margo/conformance_test_toolkit #21](https://github.com/margo/conformance_test_toolkit/pull/21) | Compose OCI 格式及归档校验；PAX 元数据、逐 requirement 结果、超时 NOT RUN、REG-037 | merged | author; GitHub 作者 zw008 | 2026-12-16：已合入 dev（a3167b2）；维护者独立复测 1177fbe 通过，文档清理 ec4f845 完成。#18 已关闭；剩余七条 Archive 规则由 #22 跟踪，无实现承诺或截止时间 |
| [eclipse-tahu/tahu #472](https://github.com/eclipse-tahu/tahu/pull/472) | Python addMetric 默认时间戳按调用时计算 | open | author; GitHub 作者 zw008 | ECA 已通过：eclipsefdn/eca SUCCESS（2026-12-02 检查）；PR 仍 open，等待维护者 review。无需重复注册或重签 ECA；后续与 #398 去重 |
| [fledge-iot/fledge #1748](https://github.com/fledge-iot/fledge/pull/1748) | 补充通知 reason.data 文档、取值方法与单条/窗口边界 | open | author; GitHub 作者 zw008 | 2026-11-18：DCO 通过，无 review/评论；#304 补充原生回调边界验证，实际服务/插件仍待验证 |
| [margo/symphony #92](https://github.com/margo/symphony/pull/92) | 并发 bundle 替换与 manifest 版本保护 | open | author; GitHub 作者 zw008 | 已补充并发场景说明；跟进当前 review/CI，真实实验环境回归仍单列 |
| [margo/symphony #93](https://github.com/margo/symphony/pull/93) | 基于最新 main 收窄为部署就绪保护；HTTP 409/400 与零写入回归 | open | author; GitHub 作者 zw008 | fc7ef8d 就绪保护已推送，过时转换路径已移除；等待维护者反馈。历史 race25次/vet 与 fork CI 不能替代现场验证 |
| [margo/sandbox #545](https://github.com/margo/sandbox/pull/545) | EasyCLI 交互部署失败传播与非交互 set-e 临时文件清理 | open | author; GitHub 作者 zw008 | 2026-12-17：已提交 fa0e9cb；7项离线测试、bash -n、ShellCheck error级及 diff检查通过；原 main 三项回归失败。等待维护者复审，不重开 #491 |

## 相关承接 PR（不是本人提交）

| 项目与记录 | 内容 | 当前状态 | 参与身份 | 下一步 |
|---|---|---|---|---|
| [margo/conformance_test_toolkit #17](https://github.com/margo/conformance_test_toolkit/pull/17) | 他人发起的 dev→main 汇总，包含 #16 | merged | related; GitHub 作者 nitparihar | 不是本人提交；核对实际运行版本 |

## 上游 issue 与讨论参与

| 项目与记录 | 内容 | 当前状态 | 参与身份 | 下一步 |
|---|---|---|---|---|
| [margo/conformance_test_toolkit #18](https://github.com/margo/conformance_test_toolkit/issues/18) | CTT 漏检 rc.3 Compose OCI 组件格式 | closed | author; GitHub 作者 zw008 | 2026-12-16：已由 #21 修复并关闭；不重开。维护者要求的剩余 REG-026/028/030–034 已另建 #22 |
| [margo/conformance_test_toolkit #19](https://github.com/margo/conformance_test_toolkit/issues/19) | OTEL 插值被误判为非 OTLP exporter | closed | author; GitHub 作者 zw008 | 关联已合并 #20；关闭不等于本地已重测 |
| [margo/sandbox #490](https://github.com/margo/sandbox/issues/490) | Compose 更新删除命名状态卷 | closed | author; GitHub 作者 zw008 | 2026-12-16 已关闭：理由为 Sandbox 不支持更新流程，不等于状态卷保留问题已修复；通过 specification #201 跟踪升级/重配置与审计状态保留验收 |
| [margo/sandbox #491](https://github.com/margo/sandbox/issues/491) | 错误 servicePort 与 CLI 误报成功 | closed | author; GitHub 作者 zw008 | 原 issue 已关闭；main 非交互错误检查已存在，交互误报成功和 set-e 清理缺口由新 PR #545 补齐；7项离线测试通过，待复审及真实环境验证 |
| [margo/specification #145](https://github.com/margo/specification/issues/145) | 参与敏感信息管理策略讨论 | open | commenter; GitHub 作者 ajcraig | 关注外部密钥引用与部署凭据边界 |
| [margo/specification-enhancements #66 comment](https://github.com/margo/specification-enhancements/pull/66#issuecomment-6730346103) | 补充 RS-485 冲突与资源预留用例 | posted; parent closed | commenter; GitHub 作者 zw008 | 2026-12-13 核对：SUP 于 12-04 closed_unmerged；核心拆分后由后续 SUP 承接，不应视为已批准。继续关注资源预留、冲突解决及秘密引用边界 |
| [margo/specification-enhancements #103 comment](https://github.com/margo/specification-enhancements/pull/103#issuecomment-6730348290) | 询问规范增强与部署衔接 | posted; parent open | commenter; GitHub 作者 zw008 | 2026-12-13：仍 open；12-11 新讨论支持可选微服务组合。关注 #168 与 core/deployment 拆分，保留卷保留和就绪期限问题；暂无要求本人改码 |
| [fledge-power/fledgepower-pivot-model #2 comment](https://github.com/fledge-power/fledgepower-pivot-model/issues/2#issuecomment-6946004370) | 提交三个 PIVOT 示例的无损读取结果，询问权威 schema 和 Python API | posted; parent open | commenter; GitHub 作者 zw008 | 等待维护者明确模型定义；这是讨论回复，不是实现 PR |
| [margo/specification #201 comment](https://github.com/margo/specification/issues/201#issuecomment-7367894577) | 提供同版本重配置与审计状态保留的应用供应商验收附录，联动 #156/回执机制 | posted; parent open | commenter; GitHub 作者 zw008 | 已于 2026-12-03 回复；等待 SUP 负责人反馈，未提交实现 PR；测试仍留到周末 |
| [margo/conformance_test_toolkit #22](https://github.com/margo/conformance_test_toolkit/issues/22) | 跟踪剩余七条 Compose Archive 校验及验收标准：REG-026/028/030–034 | open | author; GitHub 作者 zw008 | 2026-12-16：按维护者要求创建；等待社区确认范围和安排，无实现认领、截止时间或新缺陷复现声明 |

## 自身仓库 PR（不计为外部贡献）

| 项目与记录 | 内容 | 当前状态 | 参与身份 | 下一步 |
|---|---|---|---|---|
| [industrial-aiops/industrial-aiops #295](https://github.com/industrial-aiops/industrial-aiops/pull/295) | 初始 eKuiper/Tahu 互操作试验 | draft | author; GitHub 作者 zw008 | 已同步 main 0.37.0；独立编码器六项回归及现有 Sparkplug/tap 合计82项通过。保留 Draft，真实 broker/eKuiper、新增设备路径、重连/event-time/TLS 验证待完成；详见 community/PR295-REVIEW.md |
| [industrial-aiops/industrial-aiops #299](https://github.com/industrial-aiops/industrial-aiops/pull/299) | IGEL 基线、依赖下限、PKI 与社区清单 | merged | author; GitHub 作者 zw008 | IGEL/AGNES 与独立厂商 PKI 验证仍单列 |
| [industrial-aiops/industrial-aiops #300](https://github.com/industrial-aiops/industrial-aiops/pull/300) | 父节点 NDEATH 拒绝设备缓存、外部 Tahu 报文回归 | merged | author; GitHub 作者 zw008 | 已合并且包含在 v0.35.0 起的发布中；扩展独立编码器/真实 broker 生命周期验证 |
| [industrial-aiops/industrial-aiops #301](https://github.com/industrial-aiops/industrial-aiops/pull/301) | Fledge 通知函数复现及 #300 状态同步 | merged | author; GitHub 作者 zw008 | 实际 delivery-plugin 入参与完整服务仍待验证 |
| [industrial-aiops/industrial-aiops #302](https://github.com/industrial-aiops/industrial-aiops/pull/302) | Fledge/PIVOT 贡献材料与后续提交记录 | merged | author; GitHub 作者 zw008 | 已合并；对应 Fledge #1748 与 PIVOT #2 的当前状态见本次 API 快照 |
| [industrial-aiops/industrial-aiops #303](https://github.com/industrial-aiops/industrial-aiops/pull/303) | 社区贡献台账、只读 GitHub API 刷新与提交身份核对 | merged | author; GitHub 作者 zw008 | 已合并；维护 registry 并以只读 API 刷新台账；当前状态与历史实验结论分开 |
| [industrial-aiops/industrial-aiops #304](https://github.com/industrial-aiops/industrial-aiops/pull/304) | Fledge 原生投递回调边界复现及 2026-11-18 社区跟进 | merged | author; GitHub 作者 zw008 | 已合并；本地原生回调边界验证不等于完整服务，实际插件捕获仍待验证 |
| [industrial-aiops/industrial-aiops #305](https://github.com/industrial-aiops/industrial-aiops/pull/305) | 社区验证工具与 Margo 验收清单 | merged | author; GitHub 作者 zw008 | 已合并；39项本地回归通过，真实环境和原生插件验证仍待完成 |
| [industrial-aiops/industrial-aiops #306](https://github.com/industrial-aiops/industrial-aiops/pull/306) | CTT #21 审核修改与测试台账 | merged | author; GitHub 作者 zw008 | 已合并；后续 CTT #21 已合入 dev，七条剩余规则见 #22 |
| [industrial-aiops/industrial-aiops #307](https://github.com/industrial-aiops/industrial-aiops/pull/307) | Margo 贡献结果与就绪修复跟进 | merged | author; GitHub 作者 zw008 | 已合并；等待上游复审并在恢复实验环境后验证 |
| [industrial-aiops/industrial-aiops #308](https://github.com/industrial-aiops/industrial-aiops/pull/308) | Margo PR4 评估包和英文 demo | merged | author; GitHub 作者 zw008 | 已合并 main dc0e92bf；签名发布、跨厂商 WFM/Target 和 Collector 验收仍待完成 |

## 未提交的外部草稿与候选

| 项目 | 内容 | 状态 | 下一步 |
|---|---|---|---|
| OPC Foundation / UA Cloud Library | 旧 #326 已关闭；multipart 有效流长度候选补丁及 Web 回归测试已编写 | development_draft | 周末仅在私有服务运行现有测试和 multipart 新测试；未应用/编译/外投，不宣称 HTTP 缺陷已复现 |
| SEAPATH | LVM 失败路径测试补丁、源码 pin 探针及独立新鲜度诊断工具已编写 | development_draft | 周末验证原生测试及实际 timer/node_exporter；当前无已确认运行缺陷，不外投未经验证的修复 |

## 每次日常维护的跟踪顺序

1. 刷新状态，查看更新日期、review、CI 和维护者回复；避免重复提交。
2. 按待办重跑固定版本实验，记录命令、提交、证据和未验证边界。
3. 回应或修改前先准备可审阅结果；对外消息、PR、注册另行明确执行。
4. 合并后检查目标分支/发布版本是否包含变更，最后才更新本地验证结论。

刷新命令（需要 gh 已认证；只 GET，不提交或发送消息）：

```bash
python3 scripts/community/refresh_contribution_tracker.py --write
```

不加 --write 只输出 JSON 到标准输出。任何查询失败都不覆盖已有快照。
维护 contribution-registry.json 中的内容与下一步；状态保存在 contribution-snapshot.json。
新增参与记录应登记真实 URL；刷新不代替全账号活动发现，也不自动安排定时任务。
