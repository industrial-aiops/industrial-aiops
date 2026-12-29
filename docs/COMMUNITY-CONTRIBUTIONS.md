# 社区贡献与 PR 跟踪台账

## 定向状态更新 — 2026-12-29

OPC Foundation [#329](https://github.com/OPCFoundation/UA-CloudLibrary/pull/329)
已获维护者批准，于2026-12-28合并为`a425a08`，三个CI检查成功。链接中的Azure机器人留言不需要再操作。
本仓 [#327](https://github.com/industrial-aiops/industrial-aiops/pull/327) 已合入 `main`（`56cc8bbb`）。
[本地补测](community/2026-12-29-local-acceptance.md)记录了 FAT32 镜像、MQTT TLS、已发布镜像和 Fledge 发布源码的验证范围。
#281 和 #284 仍为草稿，基线是 `2fc8e18`。接收方导入器、授权设备样本和物理介质仍待验证。
IGEL 0.37.0 源评估包完成双平台软件走查，真实 API 和设备验证单列在[工作清单](COMMUNITY-WORKLIST.md)。


## 四方向执行与外部提交 — 2026-12-28

四项低耦合依赖 #313–#316 已合并；#317 pysoem 留待真实 EtherCAT 验证。
自身 [#323](https://github.com/industrial-aiops/industrial-aiops/pull/323) 修复 MQTT 重连订阅及缓存失效，
121 项相关回归和11项实际生命周期检查通过；完整CI 52319586733通过，已合入main 3120ca5，尚未发布。
新增上游 [OPC #329](https://github.com/OPCFoundation/UA-CloudLibrary/pull/329)：真实授权multipart及私有PostgreSQL，原版99通过/1失败，修复100通过。
新增上游 [Fledge #1758](https://github.com/fledge-iot/fledge/pull/1758)：递归make安装jobserver，DCO SUCCESS；原生为串行降级，模拟环境为安装失败。
OPC #329现已合并`a425a08`；Fledge #1758继续等待维护者审核。SEAPATH旧草稿已被上游测试覆盖，不重复外投；
本次835项单测/99.84%覆盖及6项真实timer/exporter合成检查通过。
[Four-direction results](community/2026-12-28-four-directions.md)。只定向刷新相关结构化记录，不改变其他记录的历史核对日期。


全量 API 快照核对：2026-11-22 09:49:16（Asia/Shanghai）；后续定向更新按下方日期记录。

只读 GitHub API 快照；不是实时状态，也不是账号全部活动清单。
合并按 merged_at 判断，closed 不自动算合并；自身 PR、他人承接 PR、
上游 issue/comment 与未外投草稿分开记录。没有把已提交等同于社区认可或认证。

重要更正：zw008 已有 Tahu #472、Margo CTT #16/#20 等外部提交。
此前本聊天中“尚未向外部提交”的概括不完整，应以本台账核对结果为准。

## 定向审核与合并 — 2026-12-28

[#321](https://github.com/industrial-aiops/industrial-aiops/pull/321) 的最终头 `9d18b6e`
通过 [CI 52192782535](https://github.com/industrial-aiops/industrial-aiops/actions/runs/52192782535)，
已合入 main `a38ac01`；随后 [#295](https://github.com/industrial-aiops/industrial-aiops/pull/295)
的最终头 `553874c`通过 [CI 52192896300](https://github.com/industrial-aiops/industrial-aiops/actions/runs/52192896300)，
退出 Draft 并合入 main `d8192a3`。两者各有8项选中的CI任务成功，文档专用任务按路由跳过。
审核重新核对原始回执、源码/产物哈希、112项原生测试XML及实际MQTT帧/窗口结果，没有阻塞项。
本次是源码集成，iaiops包版本仍为0.37.0，未发布新版本。

Fledge [#111](https://github.com/fledge-iot/fledge-service-notification/pull/111) 当前头`d0c29ee`，
DCO通过、可合并但要求维护者审核（`REVIEW_REQUIRED`），没有新评论、review或行内修改要求。
仍为外部 open PR，不算上游已接受。详细边界和后续任务见
[本轮审核记录](community/2026-12-28-merge-review.md)。以下较早记录保留原采集日期。

## Fledge 通知清理修复 — 2026-12-28

已提交 [notification-service #111](https://github.com/fledge-iot/fledge-service-notification/pull/111)，
最终候选 `d0c29ee`。官方 asset 插件同样复现原始 SIGABRT；最终修复串行化配置与删除、
阻止删除前的队列事件复活实例，并处理异常与不完整实例。
112 项原生单测通过，2 项新增回归各重复 50 次通过；原始 manager 方法对照两项均失败。
完整服务通过官方插件40轮、capture插件10轮清理，同名重建后87.3触发/50恢复回调通过，
另有10轮规则更新后直接删除通过；最终worker PID保持552。[过程、失败样本和边界](community/2026-12-28-fledge-cleanup.md)。
仍待上游审核；不写成已合并、版本矩阵认证或真机验证，#1748文档PR保持独立。

## Margo 实际复测与现行分支适配 — 2026-12-27

#92 已推送 `e6e1d40`：合入 development `dfc5693`、适配上游 WorkloadTargetID 命名，
保留原子替换与进程内并发保护。Go 1.25.10 下载已解决；旧固定对照和当前 development
都实际复现版本1/应为5，修复版本地 race25/vet及 [Linux CI](https://github.com/zw008/symphony/actions/runs/52119806013) 通过。
#93 已推送 `f33fae7`：合入 main `383f44d`，CI Sandbox pin与api/go.mod同步为 `d87507f`。
当前 main 的 PENDING/FAILED 原始对照确实留下部署行，修复版本地 manager/vendor
race25/vet及 [Linux CI](https://github.com/zw008/symphony/actions/runs/52119806807) 通过。
Sandbox #545已更新为 `59db798`，合入当前 main；原始对照仍有3项预期失败，修复版7项通过，
[独立Linux CI](https://github.com/zw008/sandbox/actions/runs/52120714808)通过。
三个现有PR说明均已更新；仍待上游审核，未合并、未另发评论。
[完整结果及日志哈希](community/2026-12-27-margo-rerun.md)。这是内存状态/响应契约和fork CI，
不算真实HTTP/WFM/device、Redis或跨副本验证；此前工具链阻塞/prepare-only状态已被本节覆盖。

## Fledge 完整本地服务的合成数据实测 — 2026-12-27

固定源码的core、storage、notification、HTTP south和真实capture插件已运行；单条值4项、
Window Average 4项回调通过。窗口值91/52/93/54来自事先声明的三样本均值，不写成触发原值。
[完整记录与失败样本](community/2026-12-27-fledge-live.md)。这是实际服务上的合成数据，
不是真实设备/客户验证；#1748仍待上游审核，没有另发PR或评论。
默认60秒抑制和双线程到达重排的失败样本保留；禁用后立即删除引发SIGABRT、并行安装jobserver
错误另列待定位，不在未做标准插件/版本对照前宣称上游缺陷或已经修复。

## 较早核对与复现准备 — 2026-12-27

只读 API 核对：Symphony #92 (`ea0170a`)、#93 (`fc7ef8d`)、Sandbox #545 (`fa0e9cb`)、
Fledge #1748 (`db24d6e`) 和 Tahu #472 (`f9e3253`) 均仍 open；没有新的未回复维护者意见。
#92 的目标为 development（PR base 快照 `dfc5693`）；本次另查 main 为 `383f44d`，
不能把旧 runner 的 `932ef32` 原始对照称为最新 main。
#93 原转换/名称冲突方案已被上游替代；当前只保留部署就绪与 HTTP 错误保护。
[本轮 pin 与验收交接](community/2026-12-27-validation-handoff.md)。尚未新跑真实 WFM/device
或完整 Fledge 插件服务，不新增外部 PR/回复；历史记录保留原采集日期。

## 定向更新：部署就绪与 CLI 剩余修复 — 2026-12-17

[Symphony #93](https://github.com/margo/symphony/pull/93) 已更新为基于当前 main 的部署就绪保护，转换相关改动已被上游替代并移除，提交 `fc7ef8d`。本地 race25次/vet 和 fork Linux focused job 通过；尚未合并。
[Sandbox #545](https://github.com/margo/sandbox/pull/545) 已提交 `fa0e9cb`，补齐 #491 关闭后仍存在的交互错误传播和非交互清理边界；7项离线测试通过，原 main 对照3项失败。
Sandbox #490 已因更新流程尚不支持而关闭，状态卷保留不算已修复，后续通过 specification #201 跟踪。
[详细记录](community/2026-12-17-margo-readiness-cli.md)。当前实验机 SSH 超时，最新 main 的真实双版本 onboarding/WFM/device 复测仍待完成；历史现场数据不改写为新版本实测。

## 定向更新：CTT #21 已合并、剩余规则另建 #22 — 2026-12-16

本节覆盖下方历史快照中的 #21/#18 状态：#21 已合入 **dev**，合并提交 `a3167b23f8f79c43f076a2aa46a4c924d22f0f42`；#18 已关闭。
[维护者独立复测](https://github.com/margo/conformance_test_toolkit/pull/21#issuecomment-7733407639)确认 `1177fbe` 的 race/vet、REG-022 与 NOT RUN 报告、0.33.0 拒绝及 0.34.0 Compose 检查通过。文档两段历史清理已推送 `ec4f845`。
按[关闭留言](https://github.com/margo/conformance_test_toolkit/issues/18#issuecomment-7760924498)要求，已创建 [#22](https://github.com/margo/conformance_test_toolkit/issues/22)，逐项列出 REG-026、028、030–034 和建议验收标准。
#22 是覆盖率跟踪项；未认领实现、未承诺截止时间，也不代表七条规则已实现或发现七个新缺陷。下方日期较早的 open/待复审描述保留为历史记录。

## 定向更新：Margo follow-up — 2026-12-13

本次仅核对 Margo 跟进项，其余历史快照不更新。
Symphony #92/#93、CTT #21 仍 open，无新的直接修改要求。
[#92 场景说明已补发](https://github.com/margo/symphony/pull/92#issuecomment-7664137635)；新重跑因工具链/依赖下载超时未执行，不新增通过结论。
规范 #237 已于 12-08 合入 pre-draft；SUP #66 于 12-04 关闭但未合并，不能算正式接受。
SUP #103 在 12-11 新增应用供应商组合场景讨论；#201 与论坛 topic 43 暂无新回复。
[详细来源与后续任务](community/2026-12-13-margo-followup.md)。

## 定向更新：Margo CTT #21 — 2026-12-12

本节仅更新 #21/#18；其余条目仍为上方注明日期的历史 API 快照。
[#21](https://github.com/margo/conformance_test_toolkit/pull/21) 已推送修复 [`1423179`](https://github.com/margo/conformance_test_toolkit/commit/1423179c5b76958cc9b423414dd89cdd09f96282)，当前 open、未合并。
四项必改已完成：全局 PAX 元数据、逐 requirement 结果、Registry 超时 NOT RUN、显式 REG-037；每行标题也加入组件名。可选 REG-040 未纳入。
macOS/arm64、Go 1.26.4：76 个 tests/subtests 通过，race 重复 5 次和 go vet 通过。
原有 digest-pinned 0.33.0 拒绝、0.34.0 接受回归保留。
[已发布测试结果](https://github.com/margo/conformance_test_toolkit/pull/21#issuecomment-7646546888)；[详细记录](community/2026-12-12-ctt21-review.md)。
等待维护者复审；合并后核对 dev 承接与 #18 关闭。无上游 CI、真实 Registry、WFM/设备或完整 CTT 验收结论。

## 本人提交的上游 PR

| 项目与记录 | 内容 | 当前状态 | 参与身份 | 下一步 |
|---|---|---|---|---|
| [margo/conformance_test_toolkit #16](https://github.com/margo/conformance_test_toolkit/pull/16) | CTT 报告记录应用包来源 | merged | author; GitHub 作者 zw008 | 已合入 dev；通过 #17 跟踪 main 的承接 |
| [margo/conformance_test_toolkit #20](https://github.com/margo/conformance_test_toolkit/pull/20) | 修复 Compose OTEL 参数插值和默认值解析 | merged | author; GitHub 作者 zw008 | 固定新提交重跑 CTT，不改写历史失败结果 |
| [margo/conformance_test_toolkit #21](https://github.com/margo/conformance_test_toolkit/pull/21) | Compose OCI 格式及归档校验；PAX 元数据、逐 requirement 结果、超时 NOT RUN、REG-037 | open（2026-12-12 核对） | author; GitHub 作者 zw008 | 2026-12-12：1423179 已推送，四项审核意见已修改；76 tests/subtests、race 重复5次、go vet 通过；结果已贴 PR，等待 nitparihar 复审。合并后核对 dev 承接及 #18 关闭；不等于完整 CTT 或设备验收 |
| [eclipse-tahu/tahu #472](https://github.com/eclipse-tahu/tahu/pull/472) | Python addMetric 默认时间戳按调用时计算 | open | author; GitHub 作者 zw008 | 2026-11-22 用户确认已注册并签署 ECA；GitHub 仍为 11-13 的旧 FAILURE，无 review/评论。官方重验返回 400：hCaptcha challenge response failed；需本人打开官方校验页完成验证码并重新验证，再核对状态；不改提交身份，与 #398 去重 |
| [fledge-iot/fledge #1748](https://github.com/fledge-iot/fledge/pull/1748) | 补充通知 reason.data 文档、取值方法与单条/窗口边界 | open | author; GitHub 作者 zw008 | 2026-11-18：DCO 通过，无 review/评论；#304 补充原生回调边界验证，实际服务/插件仍待验证 |
| [fledge-iot/fledge-service-notification #111](https://github.com/fledge-iot/fledge-service-notification/pull/111) | 通知删除与异步重配置竞态修复 | open | author; GitHub 作者 zw008 | `d0c29ee`等待review；发布源码3.2.0/3.1.0/3.1.0本地12轮清理通过，真实设备与长期测试保留 |

## 相关承接 PR（不是本人提交）

| 项目与记录 | 内容 | 当前状态 | 参与身份 | 下一步 |
|---|---|---|---|---|
| [margo/conformance_test_toolkit #17](https://github.com/margo/conformance_test_toolkit/pull/17) | 他人发起的 dev→main 汇总，包含 #16 | merged | related; GitHub 作者 nitparihar | 不是本人提交；核对实际运行版本 |

## 上游 issue 与讨论参与

| 项目与记录 | 内容 | 当前状态 | 参与身份 | 下一步 |
|---|---|---|---|---|
| [margo/conformance_test_toolkit #18](https://github.com/margo/conformance_test_toolkit/issues/18) | CTT 漏检 rc.3 Compose OCI 组件格式 | open | author; GitHub 作者 zw008 | 2026-12-12：#21 已推送 1423179，正反样例保留；等待复审/合并后核对 #18 关闭 |
| [margo/conformance_test_toolkit #19](https://github.com/margo/conformance_test_toolkit/issues/19) | OTEL 插值被误判为非 OTLP exporter | closed | author; GitHub 作者 zw008 | 关联已合并 #20；关闭不等于本地已重测 |
| [margo/sandbox #490](https://github.com/margo/sandbox/issues/490) | Compose 更新删除命名状态卷 | open | author; GitHub 作者 zw008 | 关注修复并验证审计、密钥及配置保留 |
| [margo/sandbox #491](https://github.com/margo/sandbox/issues/491) | 错误 servicePort 与 CLI 误报成功 | open | author; GitHub 作者 zw008 | 重跑拒绝参数，分别确认退出码与 WFM 状态 |
| [margo/specification #145](https://github.com/margo/specification/issues/145) | 参与敏感信息管理策略讨论 | open | commenter; GitHub 作者 ajcraig | 关注外部密钥引用与部署凭据边界 |
| [margo/specification-enhancements #66 comment](https://github.com/margo/specification-enhancements/pull/66#issuecomment-6730346103) | 补充 RS-485 冲突与资源预留用例 | posted; parent open | commenter; GitHub 作者 zw008 | 观察资源预留语义与维护者回应 |
| [margo/specification-enhancements #103 comment](https://github.com/margo/specification-enhancements/pull/103#issuecomment-6730348290) | 询问规范增强与部署衔接 | posted; parent open | commenter; GitHub 作者 zw008 | 核对后续回应和规范变更 |
| [fledge-power/fledgepower-pivot-model #2 comment](https://github.com/fledge-power/fledgepower-pivot-model/issues/2#issuecomment-6946004370) | 提交三个 PIVOT 示例的无损读取结果，询问权威 schema 和 Python API | posted; parent open | commenter; GitHub 作者 zw008 | 等待维护者明确模型定义；这是讨论回复，不是实现 PR |

## 自身仓库 PR（不计为外部贡献）

| 项目与记录 | 内容 | 当前状态 | 参与身份 | 下一步 |
|---|---|---|---|---|
| [industrial-aiops/industrial-aiops #295](https://github.com/industrial-aiops/industrial-aiops/pull/295) | 独立 eKuiper/Tahu 示例与实测回执 | merged | author; GitHub 作者 zw008 | main d8192a3；安装版0.37.0的本地合成实测完成，重连/Last Will/TLS/事件时间/真机仍单列 |
| [industrial-aiops/industrial-aiops #321](https://github.com/industrial-aiops/industrial-aiops/pull/321) | Fledge最终源码验证、贡献台账和工作清单 | merged | author; GitHub 作者 zw008 | main a38ac01；外部#111仍待维护者审核 |
| [industrial-aiops/industrial-aiops #299](https://github.com/industrial-aiops/industrial-aiops/pull/299) | IGEL 基线、依赖下限、PKI 与社区清单 | merged | author; GitHub 作者 zw008 | IGEL/AGNES 与独立厂商 PKI 验证仍单列 |
| [industrial-aiops/industrial-aiops #300](https://github.com/industrial-aiops/industrial-aiops/pull/300) | 父节点 NDEATH 拒绝设备缓存、外部 Tahu 报文回归 | merged | author; GitHub 作者 zw008 | main 已有，尚未发布；扩展 broker 生命周期矩阵 |
| [industrial-aiops/industrial-aiops #301](https://github.com/industrial-aiops/industrial-aiops/pull/301) | Fledge 通知函数复现及 #300 状态同步 | merged | author; GitHub 作者 zw008 | 实际 delivery-plugin 入参与完整服务仍待验证 |
| [industrial-aiops/industrial-aiops #302](https://github.com/industrial-aiops/industrial-aiops/pull/302) | Fledge/PIVOT 贡献材料与后续提交记录 | draft | author; GitHub 作者 zw008 | 对应上游 Fledge #1748 和 PIVOT #2 回复；自身 PR 仍单独跟踪 |
| [industrial-aiops/industrial-aiops #303](https://github.com/industrial-aiops/industrial-aiops/pull/303) | 社区贡献台账、只读 GitHub API 刷新与提交身份核对 | draft | author; GitHub 作者 zw008 | 持续刷新；包括外部 PR、讨论、ECA 阻塞和自身草稿，Draft 不等于已合入 |
| [industrial-aiops/industrial-aiops #304](https://github.com/industrial-aiops/industrial-aiops/pull/304) | Fledge 原生投递回调边界复现及 2026-11-18 社区跟进 | draft | author; GitHub 作者 zw008 | 5 组内容及失败/空回调检查通过；脚手架不等于完整服务，下一步真实插件捕获 |

## 未提交的外部草稿与候选

| 项目 | 内容 | 状态 | 下一步 |
|---|---|---|---|
| OPC Foundation / UA Cloud Library | multipart真实服务复现及修复[#329](https://github.com/OPCFoundation/UA-CloudLibrary/pull/329) | merged | `a425a08`；barnstee批准，dotnet-format与两个build成功；等待上游发版 |
| SEAPATH | 旧失败路径草稿已被上游覆盖；835单测及6项timer/exporter合成检查通过 | retired_duplicate | 无重复PR；Galaxy/Molecule、真机及客户验收单列 |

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
