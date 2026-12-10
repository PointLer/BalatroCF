# D5 money intervention mechanism diagnosis

## 结论先行

原始 `money + 1` 没有普遍制造动作权衡，主要不是分支或动作接线错误，而是当前 reference 的延续策略没有把额外现金变成动作依赖的后续经济决策：在 `SHOP` 状态固定执行 `next_round`，不购买、不 reroll；经济项只在终局用 `money / 25` 作为标量加入价值。因此同一 parent 的多数动作都得到相同的 `+0.04` normalized economy，即 `+0.004` 总价值。

## D4 raw audit 的逐动作结果

- 12 个 pair、36 个 base/causal 动作行均有有限 value。
- 35/36 行是共同平移：causal-base value delta 约为 `+0.004`，且 trace 中终局 money 增量为 `$1`。
- 1/36 行是相对差异：`CP1-P001 / buy:{"card":1}`，value 从 `0.1986667` 变为 `0.2066667`，delta `+0.008`；终局 money 从 `$8` 变为 `$10`，增量为 `$2`。
- 这 1 行仍没有改变该 pair 的 best action 或整体 rank order；D4 relation audit 仍为 best-set change `0/12`、rank-order change `0/12`。

## 唯一可见的真实经济事件

在 `CP1-P001 / buy card 1` 的原始 D2 provenance trace 中：

- base：起始 `$10`，买后 `$4`，第一次 `cash_out` 后 `$8`；
- causal：起始 `$11`，买后 `$5`，第一次 `cash_out` 后 `$10`。

也就是说，因果分支的 `$5` 跨过了游戏结算中的经济阈值，第一次 cash-out 后比 base 多 `$2`，而不是只多初始的 `$1`。这解释了该动作的 `+0.008` 相对 value shift；它是旧变换在一个真实经济阈值上的偶发显现，不是本轮新规则的结果，也不足以改变动作排序。

## 四类机制判断

| 类别 | 判断 | 证据 |
|---|---|---|
| 1. 所有动作共同平移 | **主导现象，35/36 动作行** | `D5_ACTION_VALUE_AUDIT.csv`；`rollout.py` 的 value 与 economy 公式 |
| 2. 排序不变但相对差距变化 | **1/36 动作行** | P001 buy card 1，`+0.008`，但 pair best/rank 不变 |
| 3. reference/延续策略未体现经济后果 | **存在，且是主因** | `FrozenRandomHandPolicy` 在 SHOP 固定 `next_round`，不会继续购买或 reroll；经济只在终局打分 |
| 4. 分支、动作、缓存或评分接线问题 | **当前无证据** | 12/12 legal action set 相等、12/12 control 与 base engine value 复用规则一致、36/36 trace 可追溯、0 trace error、value formula 与记录一致 |

## 下一步定位

按现有证据，第一修复目标应是 **reference/continuation**：在不改变冻结主 reference 的前提下，另行版本化一套能让后续 shop 经济选择进入 rollout 的 continuation，再按有权威方案定义的 money transform 做 3-parent revision。当前没有证据支持先修 RPC/branch/cache wiring。由于工作区缺少真正的 D5 预定变换，本 run 不实施 live revision。
