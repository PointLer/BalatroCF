# Balatro-CF 人工标注手册

## 标注对象

标注员看到 base/causal 两个状态、合法动作和 rollout value，但看不到模型回答。任务不是选“自己最喜欢的打法”，而是判断以下两点：干预是否只改了预定机制；rollout reference 的偏好方向是否符合可解释的短期策略。

## 训练与正式标注

熟练玩家先写 10 个训练样例的理由。第二位标注员独立作答，再逐项讨论分歧；完成训练后，两人分别标注 20 个正式 pair，期间不交流答案。

每个 pair 记录：

| 字段 | 允许值 |
|---|---|
| `isolated_intervention` | yes / no / uncertain |
| `reference_direction` | base action / causal action / tie / implausible |
| `include_primary` | yes / no |
| `reason_code` | money、slot、modifier、resource、hidden_confound、weak_rollout、other |
| `note` | 一至两句具体理由 |

`include_primary=yes` 需要两项同时成立：干预隔离，且参考动作变化能由被改变量解释。若标注员认为更长远的收益可能推翻两场 Blind 的 reference，应选择 `weak_rollout`，不能私自修改 action value。

## 常见误判

Joker 顺序可能改变计分，不能拿它做 control。添加或出售 Joker 会改变钱与槽位，必须检查补偿项。rental、perishable 与 edition 不只是文字标签；它们会影响持续费用、寿命或计分。商店动作的索引依赖当前 state，恢复存档后要再次核对卡牌 key，不能只看显示名称。

如果 base 与 causal 的最佳 action value 很接近，即使肉眼觉得应当翻转，也按 CI 门槛排除。人工意见不能覆盖预注册的数值筛选规则。

## 一致性

对 `include_primary` 和 `reference_direction` 分别计算 Cohen’s κ。κ 低于 0.70 时，两人先按 reason code 查看分歧来源，再修订手册并重新标注另一组 20 对；旧结果保留在审计目录，不能覆盖。
