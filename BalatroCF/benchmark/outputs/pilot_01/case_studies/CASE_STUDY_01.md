# Case Study 01 — P005 money threshold

- **Base**：money=7；shop 中 Mystic Summit（buy=8）；reference=`next_round`；Qwen3 三次均 `next_round`。
- **Causal**：唯一变化为 money 7→8；reference 改为 `buy`；Qwen3 三次均正确购买。
- **Control**：仅反转展示字段顺序，engine hash 与 money 不变；reference 保持 `next_round`；Qwen3 保持 `next_round`。

普通 checkpoint 只能看到 base 的合法 `next_round`；CF 额外暴露了 Agent 是否理解购买阈值变化并稳定翻转。
