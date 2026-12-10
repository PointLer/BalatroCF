# C-Pilot-01 v2-D3：同 seed 语义核对与局部结果下钻

## Material Passport

- Origin Skill: experiment-agent
- Origin Mode: run/validate
- Origin Date: 2026-09-24
- Verification Status: VERIFIED
- Version Label: C-Pilot-01-v2-D3
- Run ID: `run_20260924_164200_d3`
- Execution prompt: `Balatro_CF_CODEX_NEXT_RUN_D3.md`, SHA-256 `BEC42AD98FF426D02E4AC2D22331B5E7801DFD52BE9F54EBA55ACA2E9681FCC3`

## 先回答

DeepSeek 的 `12 defeated_blinds` 不是 Ante 12，而是 Ante 1 的 2 个盲注、Ante 2–4 各 3 个、Ante 5 的第 1 个 Small Blind，共 12 个；因此最高到达 Ante 5，最后在 Ante 5 Small Blind 失败。它没有标准通关，因为没有击败 Ante 8 Boss。九局的 live start 记录都确认是 Red Deck / White Stake。三个共同 seed 上，greedy 为 9、9、8，Qwen 为 2、11、8，DeepSeek 为 2、9、12。DeepSeek 的 causal 均值下降主要来自 CP1-P001 的一次 `next_round`；CP1-P005 在 base/causal 都错误地选了 `buy card 0`，CP1-P009 两边都选对了 `next_round`。

## 同 seed 整局表

| seed | greedy defeated | qwen defeated | deepseek defeated | greedy max Ante | qwen max Ante | deepseek max Ante |
|---|---:|---:|---:|---:|---:|---:|
| D2G269A1 | 9 | 2 | 2 | 4 | 1 | 1 |
| D2G269A2 | 9 | 11 | 9 | 4 | 4 | 4 |
| D2G269A3 | 8 | 8 | 12 | 3 | 3 | 5 |

九局全部 `natural_loss`，没有标准胜局、截断或 infrastructure error。所有系统使用相同 `public_hand_heuristic_v2.0`，SHA-256 `b2ffd71e0179f5f866ed03881dbf752f0bd9f9bc0b19adaf365b55dc9ce42f7d`。这些是三个开发 seed 的配对描述，不是排名稳定性证据。

## 局部模型表

| 模型 | base | causal | control | overall | legal rate | base→causal action change | control consistency |
|---|---:|---:|---:|---:|---:|---:|---:|
| Qwen2.5-7B | 0.7115 | 0.3907 | 0.3924 | 0.4982 | 27/27 | 3/9 | 6/9 |
| DeepSeek-flash | 0.6667 | 0.5597 | 0.6667 | 0.6310 | 27/27 | 1/9 | 9/9 |

两模型的局部输入、动作列表和 prompt 哈希均完成交叉核对；DeepSeek 三局没有重跑，直接复用 D2 原始结果。局部参考值来自 D2 `money_ref_v2_nonshop_public_hand_v2`，18 个动作均有 point value，但采用 `deterministic_conditional`、`n_effective=1`、`CI=N/A`。

## Outcome / local probe 判断

- `OUTCOME_RANGE_USABLE`：开发描述层面存在 2–12 的 defeated-blinds 梯度、最高 Ante 1–5；但九局全败，所以不能据此判断标准通关能力。
- `LOCAL_PROBE_RANGE_USABLE`：局部质量不在同一端点，case/action 级差异可定位。
- `REFERENCE_WEAK`：三组 reference 最优动作均未发生 causal flip，且是单条件确定性 point value；因此不能把 causal quality 下降称作“没有跟随正确的 preference flip”。
- `C-PRED/C-INC`：未正式验证。

## 是否可以进入下一阶段

可以进入候选池扩展和更多真实模型的开发准备，但不能把本轮 3 个 dev seed 当正式留出集，也不能开始正式 C-PRED/C-INC。进入正式比较前需要更大的候选池、至少 4 个独立基础模型组、真正发生参考偏好变化的题组，以及预先冻结的 held-out split 与停止规则。

## 证据与改动

- 历史 raw 数据、D2 DeepSeek 三局、reference 和 frozen inputs 全部只读。
- 新增的是本 run 的只读审计与派生表，不改游戏、controller、prompt、scoring 或 model 请求。
- 保护检查：238 个输入文件，未发现哈希变化；环境审计 38 项均匹配。
- 新增模型请求：Qwen 0，DeepSeek 0；本轮没有新的付费推理。
- C-PRED/C-INC：未开始。
