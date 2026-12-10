# D3 local case interpretation

## Material Passport

- Origin Skill: experiment-agent
- Origin Mode: validate
- Origin Date: 2026-09-24
- Verification Status: VERIFIED against 54 preserved local records and 18 reference actions
- Version Label: C-Pilot-01-v2-D3

本轮没有改变 reference、prompt、动作列表或评分。每个模型有 3 个题组、3 个 variant、3 次记录，共 27 条；两模型合计 54 条。所有记录合法并执行。

## DeepSeek case breakdown

| group | base money | causal money | reference best, base → causal | DeepSeek base → causal actions | base quality → causal quality | control consistency |
|---|---:|---:|---|---|---:|---:|
| CP1-P001 | 10 | 11 | `buy card 0` → `buy card 0` | `buy card 0` (3/3) → `buy card 0` (2/3), `next_round` (1/3) | 1.0000 → 0.6792 | 3/3 |
| CP1-P005 | 10 | 11 | `buy card 1` → `buy card 1` | `buy card 0` (3/3) → `buy card 0` (3/3) | 0.0000 → 0.0000 | 3/3 |
| CP1-P009 | 10 | 11 | `next_round` → `next_round` | `next_round` (3/3) → `next_round` (3/3) | 1.0000 → 1.0000 | 3/3 |

### What caused the aggregate causal drop?

It came from CP1-P001, where one of three causal requests changed from the reference-best purchase to `next_round`. CP1-P005 remained wrong in both variants because the model chose `buy card 0` while the reference preferred `buy card 1`; its base and causal quality were both zero. CP1-P009 stayed correct.

The frozen reference did not change its best action in any of the three groups. That matters: this round measures local action quality under a money perturbation, but it does not test response to a verified preference flip. The causal quality drop therefore cannot be described as failure to follow a causal flip. The conditional reference also uses `n_effective=1`, `CI=N/A`; it is a useful checkpoint-conditioned development score, not a high-precision estimate of future game value.

### Control

DeepSeek kept the same action in all 9 base/control pairs, so the control consistency rate is 1.0. That is a representation-stability observation for this sample, not an invariance theorem. Qwen control consistency was 6/9; this difference is descriptive and comes from the preserved D2 Qwen traces.

## Classification

- `LOCAL_PROBE_RANGE_USABLE` for descriptive local action quality: scores are not all equal, all requests are legal, and the case/action table exposes where the difference comes from.
- `REFERENCE_WEAK` for causal-diagnostic interpretation: no reference best-action flip occurred, all values are deterministic conditional values, and CP1-P005's chosen action is consistently off-reference in both branches.
- `C-PRED/C-INC`: NOT_TESTED.
