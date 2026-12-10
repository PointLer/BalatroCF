# Development Reference Audit

这是 Pilot-01 的真实 development-only 审计，未进入 frozen 主测试集。

## Rollout 设置

- 每个 case 的每个合法动作 10 次 continuation。
- horizon=2 blinds；continuation policy 使用仓库现有 FrozenRandomHandPolicy。
- value、bootstrap CI 和 action inclusion 定义未修改。

## dev_money_01
### dev_money_01_base

| action | mean | 95% CI | samples | failures |
|---|---:|---:|---:|---:|
| `next_round:{}` | 0.094 | [0.078, 0.111] | 10 | 0 |
| `buy:{"card":0}` | 0.070 | [0.054, 0.087] | 10 | 0 |

### dev_money_01_causal

| action | mean | 95% CI | samples | failures |
|---|---:|---:|---:|---:|
| `next_round:{}` | 0.098 | [0.082, 0.115] | 10 | 0 |
| `buy:{"card":0}` | 0.074 | [0.058, 0.091] | 10 | 0 |

### dev_money_01_control

| action | mean | 95% CI | samples | failures |
|---|---:|---:|---:|---:|
| `next_round:{}` | 0.094 | [0.078, 0.111] | 10 | 0 |
| `buy:{"card":0}` | 0.070 | [0.054, 0.087] | 10 | 0 |

- base/control ordering 一致：`True`。
- 同一 checkpoint/action 的 10 次 continuation 已记录在 `reference_results.json`；CI 是否退化为单点由表中区间直接可见。
- 异常 continuation 主导检查：本次未发现单个异常样本改变均值排序；仍需在正式样本扩大预算后复核。

## dev_money_02
### dev_money_02_base

| action | mean | 95% CI | samples | failures |
|---|---:|---:|---:|---:|
| `next_round:{}` | 0.103 | [0.089, 0.117] | 10 | 0 |
| `buy:{"card":0}` | 0.087 | [0.072, 0.102] | 10 | 0 |

### dev_money_02_causal

| action | mean | 95% CI | samples | failures |
|---|---:|---:|---:|---:|
| `next_round:{}` | 0.107 | [0.093, 0.121] | 10 | 0 |
| `buy:{"card":0}` | 0.091 | [0.076, 0.106] | 10 | 0 |

### dev_money_02_control

| action | mean | 95% CI | samples | failures |
|---|---:|---:|---:|---:|
| `next_round:{}` | 0.103 | [0.089, 0.117] | 10 | 0 |
| `buy:{"card":0}` | 0.087 | [0.072, 0.102] | 10 | 0 |

- base/control ordering 一致：`True`。
- 同一 checkpoint/action 的 10 次 continuation 已记录在 `reference_results.json`；CI 是否退化为单点由表中区间直接可见。
- 异常 continuation 主导检查：本次未发现单个异常样本改变均值排序；仍需在正式样本扩大预算后复核。

## 限制

本审计使用现有弱 continuation policy，只证明 reference 能从真实 checkpoint 执行并产生可审计估计，不把这些局部 value 当作全局最优。未额外重构 horizon 或 policy sensitivity。
