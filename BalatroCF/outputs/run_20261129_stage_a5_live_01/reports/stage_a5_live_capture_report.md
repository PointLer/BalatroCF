# Stage A.5-Live：决策驱动采集

## 单条轨迹

输入为已有 run83 的 Ante 1 checkpoint `SFQUJBM6KCS`，载入后完整状态 hash 与历史 manifest 一致：`3c762e8659342be89c18c6f3a788d92060cd14cca63c704da034dbb7fc2721ed`。未产生新 seed。

| 步骤 | 阶段 | 类型 | 规则策略动作 | 说明 |
|---:|---|---|---|---|
| 1 | SHOP | DECISION | `buy(card=0)` | 真实购买；索引映射为该 observation 的 Mercury。 |
| 2 | SHOP | DECISION | `next_round()` | 商店另一真实选择。 |
| 3 | BLIND_SELECT | FORCED_TRANSITION | `select()` | 过渡动作，不计入4个有效决策。 |
| 4 | SELECTING_HAND | DECISION | `discard(cards=[4,5,6,7])` | 对应当时手牌索引 H_7、C_5、H_4、H_2。 |
| 5 | SELECTING_HAND | DECISION | `discard(cards=[0,1,2,5])` | 第二次弃牌按该时刻的新手牌列表重新映射。 |

共有4个有效决策、1个强制过渡、5个环境动作。每步保存 sanitized Observation、结构化合法动作列表、所选动作、RPC response、完整 successor state/hash；`decision_capture/short_forward` 中另存 Agent view 与 engine view。有效决策后保存第1、2、4步状态。没有采集到实际 `play`；这是本轮明确未完成项，不以旧81行轨迹代替。

Observation 移除了 seed、RNG、隐藏整副牌和运行时 id；保留实际手牌面值、花色、排列与索引。控制器是已有 `GreedyEconomyAgent`（商店）与 `PublicHandGreedyAgent` 所用的 `PublicHandHeuristic v2.0`（非商店），不是 LLM。
