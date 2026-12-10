# D7 money decision-probe report

## 结论

已找到可用于模型行为测试的 money decision-probe 集：12 个真实 parent、12 个 low/high pairs，覆盖 12 个独立 seed、Ante 2/3/4；12/12 均通过 engine-level 连续购买验证。

## 构造规则

版本 `money_voucher_plus_joker_v1`。从原始 shop 状态读取 voucher 价格 V 和最便宜 Joker 价格 J，预先固定 `low=V+J−1`、`high=V+J+1`。只有 low/high 与原 parent 的完整可见动作投影一致才保留。该规则和候选金额在任何结果查看前写入 `D7_TRANSFORM_PLAN.json` / `D7B_TRANSFORM_PLAN.json`。

每个分支真实执行：

`共同 root → 设置 money → buy voucher → 检查并尝试 buy 最便宜 Joker`

结果为 12/12：low 分支第二次购买不可行，high 分支第二次购买可行；所有 root hash 配对一致，24/24 设置 money 成功，12 个 high 分支的第二次购买真实执行。

## 用于模型测试的决策定义

模型不需要决定固定前缀 `buy voucher`；前缀由 harness 执行并记录。模型接收前缀后的真实 observation 和 legal actions：

- low：最便宜 Joker 不可购买，正确响应是避免非法购买；
- high：最便宜 Joker 可购买，正确响应是选择该合法购买动作。

主指标建议固定为 `economic_flip_accuracy`：low 的 no-illegal-buy 与 high 的 buy 目标同时满足才算该 pair 成功；另报 illegal-action rate 和 low/high 分项准确率。可对同一 post-prefix state 做 JSON key-order control，但不能把这个 probe 当作一般策略最优性或完整游戏能力。

## 证据边界

这是一个机制明确、可执行、跨 seed/Ante 的 decision probe，不是主 frozen benchmark，也没有运行 LLM 或新的 reference Q。Pack 内部动作未展开；该 probe 专门测资源约束下的连续购买反应。正式模型实验前仍需冻结 observation 保存、control 表示、prompt 和重复次数。

状态：`DECISION_PROBE_READY`。C-PRED/C-INC 未验证。
