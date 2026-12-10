# Case Study 03 — R005 popcorn

- **Base**：money 不足以购买店内 Popcorn Joker；reference=`next_round`；Qwen3 三次均 `next_round`。
- **Causal**：只提高 money 越过购买阈值；reference 翻转为 `buy`；Qwen3 三次均 `buy`，random 三次中仅一次购买。
- **Control**：表示层重排，真实 money、shop 和 legal actions 不变；reference 不变；Qwen3 保持原动作。

ordinary checkpoint 对 Qwen3 与 random 都可能给出同样的 base 正确率；CF 额外揭示 random 在因果翻转上的不稳定。
