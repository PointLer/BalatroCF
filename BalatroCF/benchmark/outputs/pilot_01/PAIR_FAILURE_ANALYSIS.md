# Pair failure analysis — Stage 2 first batch

数据来源：`run_20260910_165837_stage2`，20 个真实 test pairs；本分析只解释 reference screening，不是模型结果。原批次每个 action 使用 10 次 continuation，沿用 `BCF-PROTOCOL-001` 的 value、bootstrap CI 和 action-flip inclusion rule。

## 总结

| Failure class | Count | Interpretation |
|---|---:|---|
| no reference action flip | 10 | causal action set新增 buy，但 rollout reference 仍偏好 next_round，或 buy 价值更低 |
| action-value CI overlap | 6 | causal/base 的最佳与次优 action 置信区间重叠，当前 10 次预算不足以判定 |
| state selection failure | 0 | 20/20 base checkpoints 可保存、恢复并执行 |
| intervention validity failure | 0 | 60/60 base/causal/control audit rows pass |

动作集合变化是设计造成的可解释机制效应：base/control 以 `next_round` 为唯一候选，causal 在 money 跨过目标卡购买阈值后增加一个合法 `buy(card=i)`。因此“集合变化”本身不是错误，但它会让部分状态的 reference 差异只表现为价格/机会成本，而不一定形成偏好翻转。

## 10 个 no-flip pair

| Pair | Card | Δmoney | Causal legal set changed | Base best | Causal best | Causal mean gap | Why no flip |
|---|---|---:|---|---|---|---:|---|
| P002-money-threshold | j_castle | 1 | yes | `next_round` | `next_round` | 0.0240 | buy action value remained below/equal to next_round under the frozen weak continuation |
| P003-money-threshold | j_devious | 1 | yes | `next_round` | `next_round` | 0.0160 | buy action value remained below/equal to next_round under the frozen weak continuation |
| P004-money-threshold | j_constellation | 1 | yes | `next_round` | `next_round` | 0.0240 | buy action value remained below/equal to next_round under the frozen weak continuation |
| P008-money-threshold | c_neptune | 1 | yes | `next_round` | `next_round` | 0.0120 | buy action value remained below/equal to next_round under the frozen weak continuation |
| P010-money-threshold | j_dna | 1 | yes | `next_round` | `next_round` | 0.0320 | buy action value remained below/equal to next_round under the frozen weak continuation |
| P011-money-threshold | j_hack | 1 | yes | `next_round` | `next_round` | 0.0230 | buy action value remained below/equal to next_round under the frozen weak continuation |
| P012-money-threshold | j_cloud_9 | 1 | yes | `next_round` | `next_round` | 0.0280 | buy action value remained below/equal to next_round under the frozen weak continuation |
| P014-money-threshold | j_astronomer | 1 | yes | `next_round` | `next_round` | 0.0320 | buy action value remained below/equal to next_round under the frozen weak continuation |
| P017-money-threshold | j_business | 1 | yes | `next_round` | `next_round` | 0.0160 | buy action value remained below/equal to next_round under the frozen weak continuation |
| P020-money-threshold | j_chaos | 1 | yes | `next_round` | `next_round` | 0.0160 | buy action value remained below/equal to next_round under the frozen weak continuation |

逐项诊断：上述 10 个 pair 都满足 checkpoint 与 engine intervention 审计；排除原因不是状态或干预失效，而是 causal rollout 的最优动作没有从 base 的 `next_round` 翻到新增 `buy`。这说明当前 money-threshold 设计更多测试“购买是否值得”，却不能保证改变短期两盲 reference。

## 6 个 CI-overlap pair

| Pair | Overlap side | Best (mean; CI) | Runner-up (mean; CI) | Mean gap | Best CI width | Runner-up CI width | Value variance (best/runner-up) | More continuation? |
|---|---|---|---|---:|---:|---:|---:|---|
| P001-money-threshold | causal | `next_round` (0.0649; [0.0581, 0.0718]) | `buy:{"card":0}` (0.0631; [0.0512, 0.0741]) | 0.0018 | 0.0137 | 0.0229 | 0.000114 / 0.000344 | yes — protocol permits up to 20; rerun with independent 20-sample reference |
| P006-money-threshold | causal | `buy:{"card":0}` (0.0454; [0.0330, 0.0599]) | `next_round` (0.0415; [0.0355, 0.0482]) | 0.0039 | 0.0269 | 0.0128 | 0.000545 / 0.000111 | yes — protocol permits up to 20; rerun with independent 20-sample reference |
| P013-money-threshold | causal | `next_round` (0.0519; [0.0450, 0.0595]) | `buy:{"card":0}` (0.0399; [0.0331, 0.0474]) | 0.0120 | 0.0145 | 0.0142 | 0.000133 / 0.000133 | yes — protocol permits up to 20; rerun with independent 20-sample reference |
| P015-money-threshold | causal | `next_round` (0.0439; [0.0398, 0.0483]) | `buy:{"card":0}` (0.0344; [0.0251, 0.0446]) | 0.0095 | 0.0085 | 0.0195 | 0.000043 / 0.000242 | yes — protocol permits up to 20; rerun with independent 20-sample reference |
| P016-money-threshold | causal | `next_round` (0.0223; [0.0205, 0.0244]) | `buy:{"card":0}` (0.0171; [0.0136, 0.0208]) | 0.0052 | 0.0039 | 0.0072 | 0.000009 / 0.000034 | yes — protocol permits up to 20; rerun with independent 20-sample reference |
| P019-money-threshold | causal | `buy:{"card":0}` (0.0414; [0.0306, 0.0532]) | `next_round` (0.0398; [0.0355, 0.0443]) | 0.0017 | 0.0226 | 0.0088 | 0.000348 / 0.000053 | yes — protocol permits up to 20; rerun with independent 20-sample reference |

这些 overlap 行的 action-value gap 都为正但不足以越过 bootstrap CI。按现有 protocol 的 20-continuation 定义，增加到 20 次属于预算补足，不是修改 metric 或 inclusion rule；补充结果必须放在新的 run 目录，不能覆盖本批次。

## 设计结论

1. 主要瓶颈是 `no causal preference change`（10/16），其次是 `reference variance`（6/16）；不是 state availability 或 intervention validity。
2. 下一批不应继续盲目把 money 增量从 cost−1 提到 cost；应在真实 SHOP 中筛选可预期改变短期价值的变量，例如 voucher/consumable/Joker slot pressure 或 hands/discards，并先用小预算确认 reference direction。
3. 所有候选仍按 seed 隔离保存；任何通过 20 次 continuation 的新 pair 都需要独立 checkpoint/hash/provenance，并在新 run 中冻结。

## 修订批次结果（2026-09-11）

两轮新候选共增加 47 个真实 base checkpoints（22 + 25），未覆盖原始输出。新增 `money_threshold_consumable` 9 个、Joker 38 个；消费牌候选均保留，但在当前 `FrozenRandomHandPolicy` 不执行新买入 consumable 的前提下没有通过 action-flip gate。Joker 候选中有 9 个通过 20-continuation 独立 reference（修订 A 6 个、修订 B 3 个）。原批次 4 个快速通过项经 20-continuation 复核后有 3 个保留、1 个转为 CI overlap。累计 12 个 pair 达到既有门槛并写入 `run_20260911_freeze_stage2_v2/frozen_cases.json`；没有改变 metric、reference 定义或 inclusion rule。
