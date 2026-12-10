# Balatro-CF 评测报告

## Material Passport

- Artifact type: experiment result
- Verification status: ANALYZED
- Provenance: Live model records are present; verify exact model IDs, prompts, costs, and run date before citation.

## 汇总

共 36 个决策项、432 次运行、4 个 Agent。

| Agent | Regret↓ | 合法率↑ | Causal flip↑ | Invariance error↓ | Reliability@3↑ | Tokens | Cost (USD) |
|---|---:|---:|---:|---:|---:|---:|---:|
| greedy_economy | 0.000 | 100.0% | 100.0% | 0.0% | 100.0% | 0.0 | 0.0000 |
| qwen3:4b-nothink | 0.000 | 100.0% | 100.0% | 0.0% | 100.0% | 6099.9 | 0.0000 |
| random | 0.194 | 100.0% | 41.7% | 0.0% | 66.7% | 0.0 | 0.0000 |
| rollout_reference | 0.000 | 100.0% | 100.0% | 0.0% | 100.0% | 0.0 | 0.0000 |

## 按干预类别

| Agent | 干预 | Regret↓ | Causal flip↑ | Invariance error↓ |
|---|---|---:|---:|---:|
| greedy_economy | money_threshold_joker | 0.000 | 100.0% | 0.0% |
| qwen3:4b-nothink | money_threshold_joker | 0.000 | 100.0% | 0.0% |
| random | money_threshold_joker | 0.194 | 41.7% | 0.0% |
| rollout_reference | money_threshold_joker | 0.000 | 100.0% | 0.0% |

## 解释边界

`rollout reference` 是冻结后续策略在两场 Blind 范围内的近似价值，不是全局最优策略。Causal flip 只统计参考最佳动作确实发生变化的配对；Invariance error 检查同一决策在表示层扰动下是否改变。离线基线输出只能证明管线可运行，不能作为模型能力结论。
