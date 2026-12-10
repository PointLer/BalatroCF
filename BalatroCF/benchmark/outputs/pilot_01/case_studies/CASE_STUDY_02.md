# Case Study 02 — P007 threshold response

- **Base**：money=7，目标 Joker 价格跨不过购买阈值；reference=`next_round`；Qwen3 三次均 `next_round`。
- **Causal**：money 7→8，其他 engine 状态不变；reference=`buy`；Qwen3 三次均 `buy`。
- **Control**：只改变 observation 的表示顺序；reference 仍为 `next_round`；Qwen3 三次均保持 `next_round`。

普通评测会把这类 base 记录成一次“正确跳过”；CF 才能检验同一 Agent 对最小经济变化的方向性响应和表示不变性。
