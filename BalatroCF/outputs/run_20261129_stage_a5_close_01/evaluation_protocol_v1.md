# Balatro-CF 受限局部评测协议 v1.0

协议 ID：`BCF-A5-EVAL-v1.0`  
状态：Stage A.5-Close 冻结；仅适用于下列已明确限定的动作范围。它不是完整 Balatro 动作空间规范，也不代表预测效度已经成立。

## 1. 环境与适用范围

- 游戏：Balatro 11.5 r1，Steam build `17459173`。
- 模组：Lovely 0.10.0、Steamodded 26.829.0、DebugPlus 1.5.3、BalatroBot 1.5.1；二进制和模组哈希见同 run 的 `config/environment_manifest_inherited.json` 与 `config/source_fingerprint.json`。
- 已核验的实验存档均为 RED Deck / WHITE Stake；本轮没有创建新 seed 或新开整局。
- 任何环境、动作接口、Observation 或动作映射版本变化，都必须新建 run 并重新做兼容性检查，不得混合版本结果。

## 2. Agent-visible Observation

采用 `balatro-observation-v3-stage-a5-no-seed-no-runtime-card-id`（实现：`benchmark/src/balatro_cf/action_space.py::stage_a5_observation`）：

- 移除 seed、RNG 状态、隐藏整副牌/未来牌序及卡牌运行时 `id`；保留公开卡牌身份、牌面信息和列表顺序。
- 状态按真实引擎 Observation 保存。恢复到 `SELECTING_HAND` 时，空的非活动 `shop`、`packs`、`vouchers` 字段可能被序列化器省略，不在 Observation 中伪造补回。
- 动作索引始终指向该次 Observation 中相应区域的原始零起始列表位置。执行前用完整引擎状态复核该位置对应的卡牌 key/身份；禁止以隐藏运行时 ID 代替动作索引。
- 当前手牌候选 Observation SHA-256：`b3a81854e05c110eaf2db7ffc3d7887a3dcc43dd9eb9bf4a1a2f9769f40ab306`。同一 checkpoint 恢复后的 play、discard、play replay 三个分支均得到相同的 436 项列举动作；本协议只认证执行过的动作，不把其余动作列入已认证范围。

## 3. 恢复与状态等价

1. 只从本 run 或已批准的历史实验 checkpoint 恢复；不得把中间 JSON 当成可恢复存档。
2. 在新的 run 目录保存原始 `.jkr`，记录文件 SHA-256、加载后完整状态哈希、Observation 哈希及引擎版本。
3. 对 SHOP 等完整状态必须要求完整规范化状态哈希一致。`SELECTING_HAND` 的本轮存档出现一个明确的版本内序列化差异：保存前完整哈希 `bbd71d47…`，恢复后 `836fe96a…`；变化仅为空的非活动 `shop`、`packs`、`vouchers` 区域由空对象变为省略。对恢复审计，可仅在这些区域确实为空时将其从相位活动投影中移除；其余状态必须完全一致，且合法动作列表和目标卡身份必须一致。
4. 对本轮手牌 checkpoint，保存前后相位活动投影及 436 项动作列表相同；同一恢复根状态完整哈希连续一致 3/3；同一 `play(cards=[0])` 重放后继完整哈希一致 1/1。原始哈希差异必须保留并报告，不得写成 full-state 20/20 或无条件完全一致。

## 4. 已认证动作边界

“已认证”只绑定明确的根状态、观察和参数；不代表该动作在所有阶段、所有状态下合法。

| 状态/根哈希 | 已认证的引擎动作范围 |
|---|---|
| Ante 1 SHOP，`2a355483…`（历史 seed checkpoint） | `buy(card=0)`、`reroll()`、`buy(pack=0)` |
| Ante 3 SHOP，`35c545326a…`（历史 seed checkpoint） | `buy(voucher=0)`、`sell(consumable=0)`、`reroll()`、`sell(joker=0)`（仅当时 index 0 的 `j_mail`，serializer 明确无 Eternal 标记）；出售后在该分支 `buy(card=1)` 购买 `j_splash` |
| Ante 1 `SELECTING_HAND`，恢复后根哈希 `836fe96a…` | `play(cards=[0])`，该次 index 0 是 `D_A`；`discard(cards=[1])`，该次 index 1 是 `S_K`；play 同动作恢复重放一次 |

先前 Stage A.5-Live 已在独立、明确状态上执行并记录：普通商品购买、商店 reroll、购买 booster、`pack(skip=true)`、`pack(card=0)`、voucher 购买、消耗牌出售/使用、满 Joker 槽 reroll 等 10 个动作分支。具体根状态证据仍以 Stage A.5-Live action validation 和各 `before/after` raw state 为准；不得把这些动作合并为全局合法性声明。

## 5. 禁用或未认证范围

- 所有未逐状态核验的动作参数、索引和卡牌目标均为未认证；生成器不得仅因 RPC 方法存在就将其作为正式可执行合法动作。
- Joker 出售仅允许在当前版本 serializer 清楚暴露目标 `modifier.eternal` 状态、确认目标非 Eternal 且目标身份/索引复核无误时，由引擎接口执行；本轮的 `j_mail` 结果不能推广到其他 Joker 或存档。
- 其他 Eternal/Perishable/Rental 组合、Tarot/Spectral 目标选择及特殊目标动作均不在本版认证范围；当前未能可靠确认可执行条件的动作应禁用或标为 CANDIDATE。
- 436 个手牌动作只被枚举；本轮仅实际执行 `play(cards=[0])` 与 `discard(cards=[1])`。不宣称其余组合已通过引擎认证。

## 6. 决策计数与测验长度

- 使用冻结实现 `classify_decision`：至少两个不同且可选的已验证动作签名时为 `DECISION`；恰有一个时为 `FORCED_TRANSITION`；含未决候选动作时为 `UNVERIFIED`；终局为 `TERMINAL`。
- 只有 `DECISION` 计入有效测验长度。强制过渡不计长度，但每个环境动作/RPC 与等待仍计成本。UNVERIFIED 状态不能静默跳过或当作决策，须记录并停止该测验或单独标记。
- 1、2、4 步分别表示 1、2、4 个有效决策；每步保存 observation、候选动作、被选动作、完整后继状态/哈希及错误。自然终局可提前结束并记录实际长度。
- Stage A.5-Live 已验证 4 个有效决策、5 个环境动作的路径，forward/replay 后继哈希 5/5 一致。本轮 play/discard 分支是动作接口验证，不是策略质量评估。

## 7. 就绪、终止与失败

- `play` 前必须查询真实 `play_ready`；仅在 `ready=true`、相位仍为 `SELECTING_HAND`、索引仍在当前合法动作列表内时发送。False 时仅允许配置规定的有限轮询；记录每个检查与等待，不就绪则停止，不盲目重发。
- 每个动作调用后读取真实 gamestate，检查阶段、资源、目标卡和后继差异；仅 RPC 返回成功不算动作通过。
- 自然终局（`GAME_OVER`）按引擎 outcome 记录。解析错误、非法动作、RPC/环境故障、恢复哈希失败分别记录，不得写成自然输局。预算中止或状态无法核验时 outcome 记缺失/截断，不记 loss。
- Stage A.5-Close 单轮硬预算：首次 `health` 起累计 20 分钟、最多 30 次状态改变 RPC；到限即停止。

## 8. 成本与原始记录

- `logs/rpc_cost_log.jsonl` 从首次 `health` 起逐请求保存请求方法/参数、UTC 起止时间、完整结果或异常、调用耗时、是否改变状态、是否环境动作；失败和重试也要留行，等待单独记为 `LOCAL_WAIT`。
- RPC elapsed 是客户端一次完整阻塞调用耗时，不解释为网络延迟。墙钟从首次 health 到完成，包含恢复、执行、等待及操作间时间。
- 单独汇总 RPC 次数/耗时、环境动作、有效决策、checkpoint save/load 次数与耗时、Observation sanitize/hash/write 耗时，以及新增合格 probe 的全成本。

## 9. 本轮实例

- 新手牌 probe：2 种不同动作、3 次 action call（含 play replay）；唯一 hand checkpoint SHA-256 `346f337ff71c81b4ad62f68764fc9cf3ec0301bb1a0d13a2022bbda565e1bf61`。
- Play `D_A` 后 `round.chips` 0→16、hands 4→3、hands_played 0→1；Discard `S_K` 后 discards 4→3、discards_used 0→1，hands 保持 4；两类后继不同。
- 本轮真实成本见 `reports/stage_a5_close_cost_summary.json` 和 `stage_a5_live_cost_profile.csv`；全量请求证据只认 `logs/rpc_cost_log.jsonl`。
