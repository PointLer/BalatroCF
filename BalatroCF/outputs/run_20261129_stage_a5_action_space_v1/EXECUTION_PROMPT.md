# Balatro-CF Stage A.5：动作空间完善与决策测验合格性验证

## 0. 研究背景与任务目标

请作为本项目的研究工程师，基于现有代码仓库、历史实验数据及 `decision_state_audit.md`，执行 Stage A.5。

项目长期研究目标是：在有限评测预算下，通过选择适当的决策状态与测试时域，提高局部测验对未见 Agent 长期任务表现的预测效度。

本轮只解决评测环境的可靠性和决策表达能力问题，为后续单步与短续跑对照实验建立基础。

已有离线审计发现：

- 8 个 Ante 1 快照均可恢复，当前枚举器提供 2 类、3 个具体动作，24/24 次离线规则策略选择合法，但尚未验证动作质量。
- 5 个 Ante 3 快照均位于商店，小丑牌槽已满。由于动作枚举器缺少出售、刷新、购买卡包等动作，只返回 `next_round`。
- 5 条 Ante 3 轨迹包含 81 次出牌/弃牌决策，当前合法动作数量中位数为 436，但未保存完整 Observation。
- 7 条 G2 轨迹均自然失败，最高到达 Ante 2–4。现有证据不足以区分策略能力、动作接口限制和 Seed 难度的影响。
- G2 共执行 475 个动作，耗时约 66.5 分钟，记录到的动作 RPC 延迟约占 95%。

不要把这些结果解释为 Ante 3 缺少决策价值，也不要假定增加 Seed 就能解决当前问题。

---

## 1. 执行范围与硬性限制

本轮允许：

- 离线代码审计与修改。
- 复用已有 13 个 checkpoint。
- 在隔离、可安全恢复的游戏环境中进行少量真实引擎测试。
- 使用已有规则 Agent 进行局部动作测试。
- 从已有 checkpoint 执行有限长度的局部轨迹。

本轮禁止：

- 增加新的随机 Seed。
- 启动新的完整游戏批次。
- 自动恢复 run83。
- 调用 LLM 或付费 API。
- 开展 Fisher/OED、IRT 或预测效度分析。
- 训练新的 Agent。
- 未经验证更换游戏引擎。
- 覆盖历史实验结果。

真实引擎测试的初始硬预算：

- 累计墙钟时间最多 30 分钟。
- 最多 60 次改变游戏状态的 RPC 调用，包括恢复、出牌、购买等操作。
- 最多执行 2 条局部测试轨迹，每条不超过 12 次环境动作，计入上述总预算。
- 禁止无限轮询和无限重试。

如果任一预算耗尽，保存已有结果并停止，报告尚未完成的验证项，不得自动扩大预算。

离线代码测试不受上述游戏运行预算限制。

---

## 2. Phase 1：动作空间审计与完善

### 2.1 审计现有实现

重点检查：

- `benchmark/src/balatro_cf/full_game.py`
- `legal_actions_for_state()`
- `agents.py`
- collector 中的 `_capture` 逻辑
- RPC action adapter
- Observation 规范化与 Semantic State Hash
- 已归档的 RPC discovery schema

建立三者之间的映射：

1. 游戏引擎支持的动作。
2. 当前 runner 能够枚举的动作。
3. 当前 Agent 实际能够选择和执行的动作。

如果部分功能已经完成，优先复用并验证，不重新实现。

### 2.2 完善动作空间

根据当前实际 RPC schema 和游戏规则，检查以下动作类别：

| 游戏阶段 | 待检查动作 |
|---|---|
| SHOP | buy card、buy pack、buy voucher、sell、reroll、use、next_round |
| SELECTING_HAND | play、discard、合法卡牌组合及相关参数 |
| BLIND_SELECT | select、skip（若当前规则允许） |
| PACK / CONSUMABLE | 选择、使用、目标指定、跳过等实际支持动作 |
| ROUND_EVAL | cash_out 等阶段过渡动作 |

具体 RPC 名称和参数必须以实际版本为准，不得凭空创建接口。

对于每类动作，明确：

- 适用游戏阶段。
- 必要参数及索引范围。
- 金钱、卡槽、消耗牌和其他资源约束。
- 相关 Joker、卡牌或游戏机制限制。
- 执行后预期发生的状态变化。
- 无法确认的合法性条件。

特别注意：

RPC 支持某个操作，不代表当前状态一定允许执行该操作。

例如，Joker 槽已满时可能需要出售后再购买；但不能假定所有 Joker 均可出售。

### 2.3 区分三种动作状态

建立清晰的动作验证体系：

- `CANDIDATE`：根据 schema 和状态提出，但尚未完成引擎验证。
- `RULE_VALIDATED`：满足已明确实现的静态合法性规则。
- `ENGINE_VERIFIED`：对应状态下实际执行成功，且后继状态符合预期。

不允许将未验证的候选动作直接统计为已确认合法动作。

对于无法可靠判断合法性的动作，应明确记录限制，而不是静默忽略。

### 2.4 处理组合动作空间

已有 Ante 3 出牌状态的动作数量达到 119–1274 个。

不要将所有动作组合直接序列化到未来的 LLM Prompt。

优先采用结构化动作表示：

```json
{
  "action": "play",
  "cards": [0, 2, 4]
}
```

通过确定性的参数验证器检查：

- 卡牌索引是否合法。
- 是否存在重复索引。
- 所选卡牌数量是否满足规则。
- 当前阶段是否允许对应动作。
- 实际执行目标是否与 Observation 一致。

内部可以保留组合枚举器用于规则 Agent、统计及测试。

输出中必须区分动作类别数量与具体合法动作实例数量。

---

## 3. Phase 2：利用已有 checkpoint 验证动作

### 3.1 离线测试

对全部 13 个已有 checkpoint 进行：

- 旧版与新版动作表比较。
- Observation 完整性检查。
- 动作参数检查。
- 卡牌索引映射检查。
- 资源约束检查。
- 状态语义哈希与重复度检查。

重点分析：

- 8 个 Ante 1 状态增加了哪些候选动作。
- 5 个 Ante 3 状态能否在 Joker 槽满的情况下产生新的合法决策。
- 哪些动作仍无法仅凭现有 Observation 判断合法性。

### 3.2 真实引擎分支验证

在总预算允许的情况下，选择具有代表性的 Ante 1 和 Ante 3 checkpoint，优先验证：

1. 购买普通商品。
2. 购买卡包。
3. 刷新商店。
4. 出售 Joker。
5. 出售后购买新 Joker。
6. 使用消耗牌及必要的目标参数。
7. 非法动作的拦截。

不要求在每个 checkpoint 上穷举所有动作。

优先覆盖新增动作类别、重要边界条件，以及此前存在问题的状态。

每次验证：

1. 恢复原始 checkpoint。
2. 核对恢复后的语义哈希、Observation 和动作目标。
3. 执行待验证动作。
4. 记录 RPC 返回值。
5. 检查资源变化、卡牌身份、游戏阶段和后继状态。
6. 保存测试结果。

不同测试分支必须从各自指定的原始 checkpoint 恢复，不能将前一测试产生的状态误用于后一测试。

对于关键新增动作，尽可能进行重复恢复及执行验证。

若当前 RPC 未运行，只允许在确认存档安全、具备隔离测试条件时启动一次。无法安全启动则保留离线结果，标记真实引擎验证为 BLOCKED，不反复重启。

---

## 4. Phase 3：重构 Decision-driven Collection

### 4.1 修改采集原则

将原有的 Ante-driven Collection 修改为 Decision-driven Collection。

旧逻辑：

仅在目标 Ante 的第一个 SHOP 状态保存快照。

新逻辑：

在 Agent 作出实际决策之前，记录完整、可复现的决策信息。

Ante 仍是重要的分层变量，但不再作为唯一采集触发条件。

### 4.2 区分状态类型

每个状态标记为以下类型之一：

- `DECISION`：存在至少两个不同的、具有实际语义差异的合法动作。
- `FORCED_TRANSITION`：只有一个可执行动作，主要用于流程推进。
- `TERMINAL`：游戏已终止。
- `UNVERIFIED`：动作合法性或状态完整性尚未确认。

不要将 `FORCED_TRANSITION` 计为有效选择型决策题。

但应保留这些状态的轨迹记录，因为未来短续跑实验仍需经过它们。

### 4.3 优化存储策略

不要为每一次环境动作都执行昂贵的完整 checkpoint 保存。

采用两级存储：

**Level 1：Decision Trace**

每次有效决策前保存完整 Agent Observation、动作规范、选择结果及后继状态。

**Level 2：Restorable Checkpoint**

对分层选中的代表性决策状态保存完整可恢复快照。

按阶段、Ante、动作类别和根轨迹进行采样，限制每条局部轨迹的 checkpoint 数量。

避免因频繁 save/load 再次造成严重运行开销。

### 4.4 数据结构

每个决策记录至少包含：

```text
state_id
root_id
seed
collector_policy
policy_version
environment_version
action_space_version
observation_version
ante
round
phase
decision_type
observation_path
semantic_state_hash
legal_action_categories
legal_action_count
action_verification_status
selected_action
successor_state_hash
checkpoint_path
restore_status
rpc_time
wall_time
```

完整引擎状态与 Agent-visible Observation 分开保存。

正式评测 Observation 不得包含：

- 可用于推导未来随机结果的 Seed 信息。
- 隐藏牌序。
- 未揭示的未来游戏事件。
- 与决策无关且不稳定的运行时 ID。

保留合法可见的卡牌身份、属性、排列顺序和动作索引关系。

---

## 5. Phase 4：局部测验合格性 Smoke Test

利用已有 checkpoint 及有限长度局部轨迹，验证新的采集逻辑。

至少覆盖以下情况：

- 普通商店购买决策。
- Joker 槽已满的商店决策。
- 出牌或弃牌决策。
- 只有一个合法动作的阶段过渡状态。
- 卡包或消耗牌相关决策（若当前预算和接口支持）。

优先从已有 checkpoint 推进到上述状态，不新增 Seed。

使用现有随机、经济贪心和 G2 规则策略进行少量测试。

记录：

- 是否能够正确读取完整 Observation。
- 是否能够选择并执行合法动作。
- 是否存在不同策略之间的决策分歧。
- 是否能够获得完整后继状态。
- 是否能够从 checkpoint 恢复并重放。
- 是否能够为未来 1、2、4 步测验提供连续轨迹。

本轮不评价哪种策略更优。

合法动作、策略分歧和状态可恢复性只能说明测验具备初步可用性，不能证明其具有长期预测效度。

### Probe Qualification 标准

一个状态被标记为合格的局部测验候选，至少需要满足：

1. 来自合法、可追溯的真实游戏轨迹。
2. Observation 完整且无未来信息泄漏。
3. 存在两个或更多具有语义差异的合法动作。
4. 动作参数能够正确映射到游戏引擎。
5. 具备已验证的 checkpoint 恢复能力。
6. 与已有候选的根状态关系明确。

如果只满足部分条件，记录为待认证候选。

不要把合格候选直接称为高信息量题目。

---

## 6. Phase 5：策略与成本控制

### 6.1 保留历史策略定义

不要悄悄改变 G2 的行为逻辑。

保留历史动作接口和历史 G2 配置，以确保旧实验可复现。

如果新版动作空间使原有策略的选择发生变化，应使用独立版本标识，并说明变化来源。

本轮不开发完整的 G2+ 强策略。

G2+ 的 Joker 替换、组合收益、卡包及经济决策优化留给 Stage A.6。

### 6.2 RPC 成本剖析

复用现有日志并对新增操作计时，尽可能区分：

- RPC 请求至返回的时间。
- 游戏动画和状态转换等待。
- Readiness 检查及轮询。
- 策略计算。
- Observation 序列化。
- Checkpoint 保存和恢复。

RPC elapsed time 不得直接解释为网络延迟。

如果无法从现有接口分离内部等待与传输时间，应明确报告不可分解部分。

重点回答：

- 新动作接口是否增加明显执行开销？
- 新采集机制是否产生过多 checkpoint 操作？
- 能否降低重复状态查询和无效等待？
- 获得一个合格决策候选实际需要多少资源？

不为了测量性能而重复执行完整游戏。

---

## 7. 实验验收标准

### Gate A.5-1：动作空间

已实现动作与实际 RPC schema 一致；核心新增动作具备真实引擎验证记录；非法动作能被拦截；卡牌身份与索引映射正确。

### Gate A.5-2：状态采集

能够保存真实决策时刻的完整 Observation；能够区分多动作决策与强制过渡；不再仅以第一个 SHOP 状态作为采集对象。

### Gate A.5-3：可重复性

新增功能不破坏已有确定性、语义哈希及 checkpoint 恢复协议；相关回归测试通过。

### Gate A.5-4：局部测验可用性

至少形成一批经过明确认证的局部测验候选，并证明数据结构能够支持未来单步和短续跑实验。

每个 Gate 分别标记：

`PASS / PARTIAL / FAIL / BLOCKED / NOT_TESTED`

不得通过忽略失败字段、扩大解释范围或仅完成代码实现来宣布实验通过。

---

## 8. 交付文件

按照仓库已有目录规范创建独立 Stage A.5 run_id。

建议输出：

```text
reports/
  stage_a5_action_space_audit.md
  stage_a5_engine_validation.md
  stage_a5_capture_report.md
  stage_a5_probe_qualification.md
  stage_a5_cost_profile.md
  stage_a5_final_report.md

data/
  action_space_comparison.csv
  action_validation_results.csv
  decision_trace_manifest.jsonl
  qualified_probe_manifest.csv

logs/
  stage_a5_rpc_events.jsonl

tests/
  test_action_enumeration.py
  test_action_mapping.py
  test_action_validation.py
  test_decision_capture.py
```

所有新增代码、配置和数据均须版本化，保留历史实验结果，并提供实际执行命令。

报告应包含实际数据，不生成虚构实验结果或示意性成功指标。

---

## 9. 最终汇报要求

完成后使用中文汇报：

1. 实际修改了哪些代码？
2. 新旧动作空间有什么差异？
3. 8 个 Ante 1 和 5 个 Ante 3 状态分别获得了哪些新增动作？
4. 哪些动作通过了真实引擎验证，哪些仍待验证？
5. 是否成功采集出牌/弃牌阶段的完整 Observation？
6. 新采集逻辑是否支持短续跑？
7. 当前有多少个合格且可恢复的决策测验候选？
8. 本轮实际消耗了多少时间和 RPC 调用？
9. 是否存在未解决的接口、存档或随机性问题？
10. Stage A.5 各项 Gate 是否通过？
11. 是否建议进入 Stage A.6？

最终结论必须区分工程可用性、状态覆盖、动作合法性和测量有效性。

执行完 Stage A.5 后停止。

不得自动启动 Stage A.6、大规模 Seed 采集或预测效度实验。