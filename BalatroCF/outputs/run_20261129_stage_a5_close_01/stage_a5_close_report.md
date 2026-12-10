# Balatro-CF Stage A.5-Close 实验收尾报告

**Run ID：** `run_20261129_stage_a5_close_01`  
**结论：** A.5-Close 最低工程目标已完成；冻结为受限动作协议 `BCF-A5-EVAL-v1.0`。建议准备进入 Stage A.6，但本轮不启动，等待用户明确授权。

## 结果摘要

从已有 `ante1_SFQUJBM6KCS.jkr` SHOP checkpoint（加载后完整状态哈希 `3c762e86…`）按原轨迹重放 `buy(card=0) → next_round → select`，到达真实 `SELECTING_HAND`。保存 run-scoped `.jkr`，恢复后检查手牌 Observation、合法动作及动作映射；不把中间状态 JSON 当作 checkpoint。

手牌阶段 Observation 有 8 张牌，合法动作枚举 436 项。对同一恢复根分别真实执行 `play(cards=[0])`（当前 index 0 为 `D_A`）和 `discard(cards=[1])`（当前 index 1 为 `S_K`），再从同一 checkpoint 重复 play。出牌前两次 `play_ready` 均为 true，RPC 返回及引擎后继状态均核实成功：

- 出 `D_A` 后，回合累计筹码 `0→16`，剩余出牌次数 `4→3`，已出手数 `0→1`。
- 弃 `S_K` 后，剩余弃牌次数 `4→3`、已用弃牌 `0→1`；出牌次数保持 4。
- Play replay 后继完整哈希与第一次 play 完全相同；play 与 discard 的后继不同。

**结论：** 一项手牌阶段 probe 新增为 `QUALIFIED`，范围仅为该 checkpoint 上的这两个动作及 play replay；不评价策略优劣，也不认证其余 434 个枚举动作。

## Checkpoint 差异与恢复判断

手牌阶段保存前完整状态哈希为 `bbd71d47…`，加载后为 `836fe96a…`，并非全字段完全一致。逐字段审计确认唯一差异是空的非活动 `shop`、`packs`、`vouchers` 区域在恢复后被省略。手牌、游戏阶段、回合资源及其他活动状态完全一致；相位活动投影相同，恢复前后合法动作列表为 436/436。以加载后的实际状态作为 canonical checkpoint root，三条分支恢复哈希均为 `836fe96a…`（3/3），play successor 重放 1/1 一致。

因此，**手牌决策所需状态与动作映射的恢复通过；全 raw state hash 的严格等值未通过**。这个序列化差异被保留在协议与 manifest 中，没有用它冒充全状态哈希一致，也没有影响本轮精确执行的动作和分支复现。

## Eternal-safe Joker 出售

从已有 Ante 3 SHOP checkpoint（根哈希 `35c54532…`）恢复后，目标 Joker index 0 为 `j_mail`，gamestate 的 `modifier` 为空列表。当前固定版本 `gamestate.lua` 的 `extract_card_modifier` 只在 `card.ability.eternal` 为真时输出 `modifier.eternal=true`；因此该精确实例被判定为非 Eternal。`sell.lua` 检查目标索引后调用游戏原生 `G.FUNCS.sell_card`，本轮未直接改写引擎状态，也未测试任何 Eternal 卡。

真实执行 `sell(joker=0)`：金钱 `29→31`、Joker 数量 `5→4`、`j_mail` 消失；随后在同一分支按当前商店索引 `buy(card=1)` 买入 `j_splash`：金钱 `31→28`、Joker 数量 `4→5`。这是对该 root/实例的 ENGINE_VERIFIED 证据，不推广到其他 Joker、修饰状态或通用出售规则。无法从稳定 Observation 识别目标合法性时仍须禁用出售。Tarot/Spectral 目标动作未测试，继续排除。

## 继承结果与 Gate

按要求继承且不重跑：Stage A.5-Live 的 10 个成功引擎分支、4 个有效决策/5 个环境动作、forward/replay 后继 5/5 一致、2 个既有受限 `QUALIFIED` probe、12 个 `PARTIAL` 候选及 67 项全套测试通过。历史原始日志及 Main/supplemental 冻结文件未修改。该运行没有改动项目运行时代码；新增代码仅为 run-scoped 实验和报告整理脚本。

| Gate | 状态 | 证据与边界 |
|---|---|---|
| A.5-1 动作空间验证 | PARTIAL | 新增真实 play、discard、精确非-Eternal Joker sale 与售后购买；全动作空间仍未认证。 |
| A.5-2 决策驱动采集 | PASS（限定手牌样例） | 完整 sanitized Observation、实际动作参数、选中卡身份、前后状态和分支 provenance 均保存；没有新 Seed。 |
| A.5-3 状态恢复/重放 | PASS（相位活动状态范围） | 3/3 恢复到相同 canonical loaded root，合法动作集合一致，play replay 1/1 相同；保存前后 raw full hash 的空非活动字段差异仍作为明确限制。旧短续跑 5/5 不变。 |
| A.5-4 Probe 认证 | PASS（受限协议） | 现有 2 个 SHOP `QUALIFIED` 加本轮 1 个手牌 `QUALIFIED`；12 个历史 `PARTIAL` 保持。动作范围详见更新 manifest。 |

## RPC 与成本

成本从第一次 `health` 起累计，日志覆盖所有四次 health 探查、discovery、gamestate、checkpoint save/load、环境动作、清理菜单及状态断言失败后的安全停止。最初两次运行在脚本的阶段前置断言处安全终止；实际 RPC 均成功且未发送 play/discard；随后修正阶段序列后完成。该调试开销计入总墙钟，但不计入 probe 数量。

| 成本项 | 实际值 |
|---|---:|
| 首次 health 至最后 health 总墙钟 | 341.767 秒（5分41.767秒，含两次本地阶段断言修正） |
| RPC 调用 / RPC 错误 | 78 / 0 |
| RPC 累计客户端阻塞耗时 | 103.141 秒（不是网络延迟） |
| 状态改变 RPC 尝试 | 27 / 上限30 |
| 环境动作 RPC 尝试 | 13 |
| 手牌有效决策动作调用 | 3（play、discard、play replay；两种不同动作） |
| Checkpoint save / load | 2 次 / 10 次 |
| Save / load RPC 耗时 | 0.099 秒 / 28.671 秒 |
| Observation 本地清洗、哈希与写盘 | 12 次，合计0.038秒；gamestate RPC 耗时另计 |
| 轮询等待 | 0 次 / 0秒 |
| 新增合格 probe | 1；含调试在内的全 run 成本约341.767秒/项 |

全量逐调用证据位于 `logs/rpc_cost_log.jsonl`；按方法成本表为 `stage_a5_live_cost_profile.csv`。原始 RPC 时间是完整客户端阻塞时间，不等同网络延迟。

## Runtime、代码与测试

- Runtime 首次检查在 MENU、结束也回到 MENU；开始/结束 health 均为 `ok`，live `rpc.discover` 可用。未启动新局、未修改用户存档、未新增 Seed、未调用 LLM/API。
- 当前 Balatro/Mod 文件哈希与继承的 A.5-Live 环境 manifest 一致；详见 `config/source_fingerprint.json`。Balatro 11.5 r1/build17459173，Lovely 0.10.0、Steamodded 26.829.0、DebugPlus 1.5.3、BalatroBot 1.5.1。
- 本轮 `python -m py_compile` 对运行脚本和报告生成脚本通过；离线产物校验确认 Observation 无 seed/RNG/隐藏整副牌/runtime id，436 项动作列表稳定，分支/manifest/cost ledger 相互一致。
- 项目全套 67 项 pytest 继承 Stage A.5-Live 的通过结果，本轮未重复跑；本轮未改项目运行时代码，旧测试适用范围没有变化。

## Stage A.6 建议

**建议：GO（需用户授权），但只先做小规模 Stage A.6 工程/采集烟测，不宣称预测效度或 Stage A/B 已通过。** 建议最多使用两个已存在 seed（`SFQC9MERQW8`、`SFQUJBM6KCS`），每个配合既有 G0 random-legal、G1 greedy-economy、G2 public-hand-greedy 三种策略配置；Red Deck / White Stake；六个组合共享 seed；总墙钟上限60分钟。具体顺序、每局上限及截断规则见 `stage_a6_proposed_config.yaml`。

这两个 seed 已在旧运行中使用，所以该配置只能复核工程链路/描述状态覆盖，**不是独立 held-out 样本，也不能用于确认性预测效度**。预算截断记缺失，不记自然败局。A.6 尚未启动；只有用户明确授权后才执行。

## 交付索引

- [本报告](stage_a5_close_report.md)
- [分支验证表](play_discard_branch_validation.csv)
- [冻结协议 v1.0](evaluation_protocol_v1.md)
- [更新后的合格 probe manifest](qualified_probe_manifest.csv)
- [完整 RPC 成本日志](logs/rpc_cost_log.jsonl)
- [A.6 拟议配置](stage_a6_proposed_config.yaml)
- 配置、checkpoint、副本、Observation、前后状态、分支及成本摘要均保留在本 run 下。

## Material Passport

- **材料来源：** 本轮 Stage A.5-Close 用户任务；继承 Stage A.5-Live run；只读复用 Ante 1/3 历史 checkpoint。
- **方法：** live RPC 恢复与动作执行、固定版本 Mod 源码审计、状态/动作/观察哈希核对、逐调用成本记录。
- **可支持的结论：** 一项受限手牌 probe 可从真实 checkpoint 恢复并执行 play/discard；相同 play 可重放；某个已确认非 Eternal 的 `j_mail` 实例可售出并后续购买 `j_splash`。
- **不能支持的结论：** 完整 Balatro 动作空间认证、所有 Joker 的通用出售安全性、策略优劣、LLM能力差异、预测效度或 Stage A/B 通过。
- **可复现入口：** `RUN_MANIFEST.md`、`config/run_config.json`、`config/source_fingerprint.json`、`logs/rpc_cost_log.jsonl` 与 run-scoped scripts。
