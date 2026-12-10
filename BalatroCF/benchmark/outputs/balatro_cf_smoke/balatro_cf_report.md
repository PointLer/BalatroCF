# Balatro-CF 评测报告

## Material Passport

- Artifact type: experiment result
- Verification status: ANALYZED
- Provenance: Offline baselines only; these results are pipeline tests, not model findings.

## 汇总

共 9 个决策项、81 次运行、3 个 Agent。

| Agent | Regret↓ | 合法率↑ | Causal flip↑ | Invariance error↓ | Reliability@3↑ | Tokens | Cost (USD) |
|---|---:|---:|---:|---:|---:|---:|---:|
| greedy_economy | 0.611 | 100.0% | 0.0% | 0.0% | 0.0% | 0.0 | 0.0000 |
| random | 0.458 | 100.0% | 11.1% | 66.7% | 0.0% | 0.0 | 0.0000 |
| rollout_reference | 0.000 | 100.0% | 100.0% | 0.0% | 100.0% | 0.0 | 0.0000 |

## 按干预类别

| Agent | 干预 | Regret↓ | Causal flip↑ | Invariance error↓ |
|---|---|---:|---:|---:|
| greedy_economy | joker_slot_pressure | 0.423 | 0.0% | 0.0% |
| greedy_economy | money_threshold | 1.000 | 0.0% | 0.0% |
| greedy_economy | rental_attribute | 0.409 | 0.0% | 0.0% |
| random | joker_slot_pressure | 0.474 | 0.0% | 100.0% |
| random | money_threshold | 0.419 | 33.3% | 33.3% |
| random | rental_attribute | 0.482 | 0.0% | 66.7% |
| rollout_reference | joker_slot_pressure | 0.000 | 100.0% | 0.0% |
| rollout_reference | money_threshold | 0.000 | 100.0% | 0.0% |
| rollout_reference | rental_attribute | 0.000 | 100.0% | 0.0% |

## 解释边界

`rollout reference` 是冻结后续策略在两场 Blind 范围内的近似价值，不是全局最优策略。Causal flip 只统计参考最佳动作确实发生变化的配对；Invariance error 检查同一决策在表示层扰动下是否改变。离线基线输出只能证明管线可运行，不能作为模型能力结论。
