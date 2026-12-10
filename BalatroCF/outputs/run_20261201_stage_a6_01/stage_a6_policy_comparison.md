# Stage A.6 采集策略比较

## 实际覆盖

六条既定轨迹均执行：两个已使用的工程 Seed × G0 Random Legal、G1 Greedy Economy、G2 Public Hand Greedy。全部为规则策略，不含 LLM。状态按 seed / trajectory 依赖关系描述，以下是工程覆盖结果，不是策略质量或泛化效度比较。

| 策略 | 轨迹数 | 有效决策 | 唯一状态 | 阶段/Ante 覆盖 | 游戏结果 |
|---|---:|---:|---:|---|---|
| G0 Random Legal | 2 | 16 | 20 条记录覆盖于 2 个种子 | 仅 SELECTING_HAND、BLIND_SELECT、GAME_OVER；最高 Ante 1 | 2 局自然失败，均 9 步 |
| G1 Greedy Economy | 2 | 8 | 12 条记录覆盖于 2 个种子 | 仅 SELECTING_HAND、BLIND_SELECT、GAME_OVER；最高 Ante 1 | 2 局自然失败，均 5 步 |
| G2 Public Hand Greedy | 2 | 93 | 135 条记录 | SHOP、SELECTING_HAND、BLIND_SELECT、ROUND_EVAL；最高 Ante 3 | 第1 Seed 自然失败于 Ante 2（54步、5次击败盲注）；第2 Seed 在80步上限截断于 Ante 3（8次击败盲注） |

## 可支持的结论

- G2 在相同冻结 seed 上产生了明显更广的商店、手牌及中期状态覆盖；G0/G1 的现有非商店行为很快结束在 Ante 1。因此，当前状态池的覆盖差异主要与策略/状态访问路径有关，而不是 observation 采集器漏记了 SHOP。
- 这不是能力比较：G0/G1 未获得与 G2 等量的中后期决策机会，且只有两个已使用的工程 seed。不得从这些结果推断未见 agent 的长期表现。
- 全体共记录 117 个有效策略决策、45 个强制过渡、5 个终止记录；159 个唯一引擎语义状态对应159个唯一 observation。四组状态在多个轨迹中重复，共8条重复记录；未观察到同一 observation hash 对应多个 semantic state hash。
- 动作接口有162次实际轨迹动作，均通过 `RULE_VALIDATED`；另有5次 alternate branch 执行。SHOP 的受限可执行动作包含 buy-card、buy-pack、buy-voucher 与 next-round 类别；手牌阶段包含 play 与 discard。该结果不表示完整 Balatro 动作空间已认证。

## 建议

A.6 的工程采集目标已达到：短期无需为了凑状态数再重复这两个 seed，也无需立即改造 G2。未来如要做预测效度，必须另行授权 Stage B，并在冻结方案中设置独立 seed / Agent-family 留出；若目标是获得更多中后期状态，再单独评估是否延长 G2 轨迹或降低单次状态成本。
