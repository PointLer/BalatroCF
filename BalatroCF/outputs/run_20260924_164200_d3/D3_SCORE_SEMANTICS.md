# D3 score semantics

## Material Passport

- Origin Skill: experiment-agent
- Origin Mode: validate/run evidence reanalysis
- Origin Date: 2026-09-24
- Verification Status: VERIFIED against preserved D2 traces
- Version Label: C-Pilot-01-v2-D3

`defeated_blinds` 是已经完成结算的盲注数量，不是 Ante 数量。Balatro 官方 FAQ 说明一个 Ante 含 Small、Big、Boss 三轮，传统局在 Ante 8 的特殊 Boss 结束；因此不能把 `12` 写成 Ante 12，也不能只做 `12 / 3` 的推断。[Balatro 官方 FAQ](https://www.playbalatro.com/faq/)

本轮 12 的实际序列来自 DeepSeek 的 D2G269A3 事件：

```text
Ante 1: Small, Big                         = 2
Ante 2: Boss, Small, Big                   = 3
Ante 3: Boss, Small, Big                   = 3
Ante 4: Boss, Small, Big                   = 3
Ante 5: Small                              = 1
总计                                      = 12
```

所以它代表“完成 Ante 1 的前两盲注、完整通过 Ante 2–4，并进入 Ante 5 的 Small Blind 后失败”。live 记录的 `max_ante_reached=5` 与该事件序列一致；它不是标准通关。标准通关要求击败 Ante 8 的最终 Boss，本轮三系统九局没有任何一局达到该状态。

所有九局的起局 RPC 和 start gamestate 都确认：

- `deck_raw=RED`，Red Deck（红色牌组）；
- `stake_raw=WHITE`，White Stake（白注，难度颜色不是牌组颜色）；
- `seed` 与登记的 D2 seed 一致。

## 同 seed 解释

| seed | GREEDY | QWEN | DEEPSEEK |
|---|---|---|---|
| D2G269A1 | 9：Ante 4 Small 失败 | 2：Ante 1 Boss 失败 | 2：Ante 1 Boss 失败 |
| D2G269A2 | 9：Ante 4 Small 失败 | 11：Ante 4 Boss 失败 | 9：Ante 4 Small 失败 |
| D2G269A3 | 8：Ante 3 Boss 失败 | 8：Ante 3 Boss 失败 | 12：Ante 5 Small 失败 |

三组事件均无 skip；`shops_entered` 等于每次结算后进入商店的次数。逐事件证据在 `blind_timeline_derived.jsonl`，原始 trace 行号保留在每条记录中。
