# Stage A.5-Live：短续跑与重放

- 根 checkpoint：`ante1_SFQUJBM6KCS.jkr`；预期/实际 root hash 均为 `3c762e8659342be89c18c6f3a788d92060cd14cca63c704da034dbb7fc2721ed`。
- Forward：4 个有效决策、5 个环境动作，耗时 15.59s。
- Replay：从同一根 checkpoint 重放同一动作序列，4 个有效决策、5 个环境动作，耗时 15.42s。
- 每一步 successor hash 一致：5/5 PASS。保存第1/2/4有效决策后状态，详见 `../data/states/short_forward_after_decision_*.json` 和 replay 对应文件。
- 动作序列：`SHOP:buy; SHOP:next_round; BLIND_SELECT:select; SELECTING_HAND:discard; SELECTING_HAND:discard`。
- 因此1步、2步和4步的状态记录/重放机制可用；这里只验证工程可复现，不评价策略优劣或预测效度。短续跑不含 `play` 动作，不能据此声称出牌观察已验收。
