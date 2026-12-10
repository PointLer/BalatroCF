# Balatro-CF｜CODEX_NEXT_RUN：D3 同 Seed 公平对照与成绩语义校准

**版本：v1.0 · 2026-09-24**  
**定位：C-Pilot-01 v2 的最新执行指令**  
**本文件替代上一轮 `CODEX_NEXT_RUN.md` 作为当前唯一执行 Prompt；旧 Prompt 归档，不作为当前依据。**

---

## 0. 当前目标

请接续 MAIN 的 Balatro-CF 工作区。

本轮不再扩大题库，不再开发新的 intervention family，也不重新调 non-shop controller。
目标只有三个：

1. **把 D2 的成绩语义解释清楚**：`defeated_blinds=12` 到底对应最高 Ante、跳过数、Boss 进度和实际注级；
2. **补齐同 seed 的公平整局对照**：GREEDY / QWEN / DEEPSEEK 在完全相同的 3 个 D2 seeds 上各有一局；
3. **把局部 CF 结果解释到 case/action 层**：base / causal / control 为什么得到不同 quality，而不是只给三个均值。

本轮仍属于开发验证，**C-PRED / C-INC 不做正式结论**。

---

# 1. 真实起点：必须先核对原始产物

用户最新执行摘要：

- DeepSeek 已通过官方 API 自动接入；
- 实际固定模型：`deepseek-flash`；
- DeepSeek 局部请求：27/27 合法、执行并完成评分；
- DeepSeek 新增模型请求：65/150；
- DeepSeek 三个完整开发局均自然结束：
  - `D2G269A1`: `defeated_blinds = 2`
  - `D2G269A2`: `defeated_blinds = 9`
  - `D2G269A3`: `defeated_blinds = 12`
- DeepSeek 局部汇总：
  - base quality ≈ 0.6667
  - causal quality ≈ 0.5597
  - control quality ≈ 0.6667
  - overall quality ≈ 0.6310
- C-PRED / C-INC 尚未正式验证。

先读取实际最新：

```text
D2_DEEPSEEK_REPORT.md
D2_REPORT.md（若存在）
D2_GAMEPLAY_TABLE.csv
D2_LOCAL_MODEL_RESULTS.csv
game_runs.jsonl
model_requests.jsonl
reference_v2_manifest.json
reference_v2_values.jsonl
systems_manifest.json
seed_registry_delta.json
RUN_MANIFEST.md
public_hand_heuristic_v2.0
full_game / scoring / event counting code
```

文件名不同则从最新 run manifest 找真实路径。
不能根据截图补造字段。

保存当前源码 commit / patch hash、环境指纹、nonshop 配置和 D2 数据哈希。

旧 Main / supplemental / historical reference 不修改。

---

# 2. 先解释 `defeated_blinds`，禁止把 12 写成 Ante 12

对每个 D2 DeepSeek game，从真实事件和终止前状态恢复：

```text
seed
deck_raw
stake_raw
deck_human_name
stake_human_name
start_ante
max_ante_reached
blinds_entered
defeated_blinds
skipped_blinds
boss_blinds_defeated
shops_entered
shop_decisions
final_ante
final_blind_key
final_blind_human_name
last_blind_score
last_blind_target
termination_reason
```

规则：

- `defeated_blinds` 是**战胜的 blind 数**，不是 Ante 数；
- 一个 Ante 通常包含 Small / Big / Boss 三个 blind，但 skip 会破坏简单 `blinds/3` 对应；
- 不允许用 `12 / 3 = 4` 直接替代真实 `max_ante_reached`；
- 若无 skip 且事件完整，可以在报告中附解释：“12 个被击败 blind 等价于完成 4 个完整 Ante 并进入下一 Ante”，但仍以 live/event 记录为准；
- 若有 skip，明确列出，不能反推；
- `WHITE` stake 与 `RED` deck 是两个不同维度；
- 牌组/注级必须从实际 live/config + 本地稳定映射核实；
- 若中文名未在代码中存在，可同时输出 raw enum + 英文官方名称，不猜译。

输出：

```text
D3_SCORE_SEMANTICS.md
D3_GAME_TRACE_SUMMARY.csv
```

---

# 3. 核验 DeepSeek 是否达到“通关”或仅是中段进度

标准游戏是否胜利必须使用真实终止状态 / boss progression 判定。

不得根据：
- defeated_blinds 数值大；
- max Ante 大；
- 某局 score 很高

就自行写 “win”。

对每局明确分类：

```text
natural_loss
standard_win
truncated
agent_action_error
infrastructure_error
```

另外记录：
- 是否击败 Ante 8 Boss；
- 若进入 endless，记录但本项目正式 outcome 仍按标准局终止协议处理；
- 本轮开发局如果原 runner 在标准失败处结束，则不更改旧结果。

不要在本轮重新跑 DeepSeek 来“验证 12 很强”。

---

# 4. 完成 D2 三个 seed 的同条件三系统对照

D2 的三个 DeepSeek seeds 已开发暴露，但仍可用于本轮**开发配对比较**。

冻结：

```text
Z_D3_PAIRED = {D2G269A1, D2G269A2, D2G269A3}
```

系统：

1. `GREEDY_SHOP`
2. `QWEN_LOCAL`（冻结的 `qwen2.5:7b` 配置）
3. `DEEPSEEK_API`（冻结的 `deepseek-flash` 配置）

共同条件：
- `public_hand_heuristic_v2.0`
- 相同 Red Deck / White Stake（以 live 核实为准）
- 相同观察/动作/stateless 接口
- 相同失败处理
- 相同游戏上限
- 不让规则策略接管 LLM shop decisions

### 4.1 复用已有 DeepSeek

若 D2 DeepSeek 三局：
- seed；
- controller hash；
- game config；
- model config；
- event logger

与本轮完全一致，则直接复用，不重跑。

### 4.2 Qwen / greedy

先查是否已有 **相同这三个 seed** 的有效 Qwen / greedy 游戏。
完全一致才复用。

缺失的才补跑。

本轮最多新增：
- greedy：3局
- Qwen：3局
- DeepSeek：0局（除非原始记录损坏且无法恢复；需要在报告中说明）

不得新增/替换 seed。

每局仍使用已有更严格上限；若无：

```text
max_state_transition_rpc = 1000
max_wall_time = 15 min
max_shop_model_requests = 50
```

自然失败保留，不能因为某模型表现差而换 seed。

---

# 5. 同 seed 战绩是本轮第一主表

输出：

```text
D3_PAIRED_GAME_RESULTS.csv
```

列：

```text
seed
system
model_id
deck
stake
max_ante_reached
boss_blinds_defeated
defeated_blinds
skipped_blinds
shops_entered
shop_decisions
model_requests
last_blind
last_blind_score
last_blind_target
game_result
termination_reason
input_tokens
output_tokens
wall_time
api_cost
source_run_id
```

报告第一张表必须按 seed 并排：

| seed | greedy defeated | qwen defeated | deepseek defeated | greedy max Ante | qwen max Ante | deepseek max Ante |
|---|---:|---:|---:|---:|---:|---:|

第二张表再报告各 system 的描述性均值。

只有 3 个 dev seed：
- 不输出显著性；
- 不宣称模型排名稳定；
- 不宣称 human-level；
- 不宣称小题集预测成立。

---

# 6. 把局部 base / causal / control 解释到 case 层

当前 DeepSeek 汇总只给：

```text
base     quality ~ 0.6667
causal   quality ~ 0.5597
control  quality ~ 0.6667
```

本轮必须生成：

```text
D3_LOCAL_CASE_BREAKDOWN.csv
```

对 3 个 money groups × 3 variants × repeats，至少记录：

```text
group_id
variant
money/base target field values
repeat_id
model_id
chosen_action
reference_best_actions
chosen_action_Q
best_Q
normalized_regret
local_quality
legal
control_semantically_equal_to_base
reference_uncertainty
```

每个 group 另输出一行解释：

```text
base_expected_preference
causal_expected_preference
did_reference_order_change
did_model_action_change
control_action_same_as_base
quality_change_base_to_causal
```

重要解释规则：

- `base`：原始状态；
- `causal`：只改变冻结的决策相关 money 变量，并由真实 engine/reference 重新估值；
- `control`：游戏语义与 base 相同，仅表示层改变；
- `overall`：三类请求的聚合摘要，不是第四种游戏状态。

`base = control` 的均值相同，只能描述为：
“本轮汇总下没有观察到平均质量差异 / 可能具有表示稳定性信号”。

不能直接写：
“模型通过了 invariance theorem”。

`causal quality` 下降表示：
在这些 money 干预状态下，DeepSeek 相对 reference 的平均 regret 更大。

这**不等于**：
- causal 干预应该让模型表现提高；
- 模型必须改变动作；
- 模型没有因果推理能力。

是否响应正确必须看：
`reference preference change` 与 `model action change` 是否在 case 层一致。

输出：

```text
D3_LOCAL_INTERPRETATION.md
```

---

# 7. Qwen 与 DeepSeek 局部公平表

若 D2 已经有 Qwen 的相同 3 groups × 3 variants × 3 repeats：
直接从原始记录生成同版 reference 对照。

若只有每输入一次：
本轮允许补齐到每输入 3 repeats，前提是：
- Qwen config 与 D2 冻结版本一致；
- 不修改 prompt / actions / reference；
- 最多新增 18 个 Qwen 请求。

DeepSeek 已有 27/27，不重复。

输出：

```text
D3_LOCAL_TWO_MODEL_COMPARISON.csv
```

表：

| 模型 | base | causal | control | overall | legal rate | base→causal action-change | control consistency |
|---|---:|---:|---:|---:|---:|---:|---:|

这些仍然只是 3 个开发题组的描述性数据。

---

# 8. 检查当前研究路线是否存在 ceiling / floor

本轮仅做描述性 gate，不改变协议。

分别检查：

### 整局 outcome
- 三个系统是否全部几乎相同？
- 是否全部在很早阶段失败？
- 是否至少存在两个不同的 defeated_blinds 水平？
- DeepSeek 12 blinds 是否接近标准胜利上限，要用真实 standard-win 条件判断，不能按感觉。

### 局部 probes
- 是否所有模型 quality 接近 1？
- 是否所有题都给同一 action？
- causal 是否真的改变 reference preference；
- control 是否产生意外差异。

输出状态之一：

```text
OUTCOME_RANGE_USABLE
OUTCOME_RANGE_TOO_NARROW
LOCAL_PROBE_RANGE_USABLE
LOCAL_PROBE_CEILING
LOCAL_PROBE_FLOOR
LOCAL_PROBE_REFERENCE_WEAK
```

这些是开发判定，不是论文结论。

---

# 9. 元宝 / Tencent 本轮只做 provider 识别，不运行模型

如果工作区已有用户提供的元宝/Tencent API 配置：
- 只识别 provider/source；
- 若官方接口可发现 model list，可保存可用模型列表；
- 不发送正式实验请求；
- 不把 provider 未识别当作 D3 主任务阻塞。

输出：

```text
provider_inventory.json
```

若无法唯一识别，记录 `YUANBAO_PROVIDER_UNRESOLVED`。

本轮不为了凑第三模型组猜 endpoint。

---

# 10. 本轮请求预算

新增：

```text
Qwen <= 30 requests
DeepSeek <= 5 requests
```

DeepSeek 默认不需要新增实验请求；
上限仅留给必要 API health / metadata 检查。

greedy 不计 LLM 请求。

不运行 `deepseek-v4-pro`。
不新增其他付费模型。

---

# 11. 本轮禁止事项

不要：
- 扩 60 题池；
- 修 Joker family；
- 调 nonshop controller；
- 运行正式 C-PRED / C-INC；
- 用 3 个 dev seeds 做显著性；
- 把 DeepSeek 12 blinds 写成 Ante 12；
- 把 DeepSeek 结果写成人类巅峰；
- 根据表现换 seed、模型或 prompt；
- 重跑已有有效 DeepSeek 三局；
- 将 Qwen / DeepSeek 的模式或温度变体当独立基础模型组。

---

# 12. 交付

```text
D3_REPORT.md
D3_SCORE_SEMANTICS.md
D3_GAME_TRACE_SUMMARY.csv
D3_PAIRED_GAME_RESULTS.csv
D3_LOCAL_CASE_BREAKDOWN.csv
D3_LOCAL_INTERPRETATION.md
D3_LOCAL_TWO_MODEL_COMPARISON.csv
provider_inventory.json
request_ledger_delta.jsonl
readiness.json
RUN_MANIFEST.md
```

---

# 13. 最终回复格式

首先用不超过 250 字回答：

1. `12 defeated blinds` 实际代表什么，最高 Ante 是多少；
2. 实际 Deck / Stake 是什么；
3. DeepSeek 是否标准通关；
4. 三个共同 seed 上 greedy / Qwen / DeepSeek 的实际结果；
5. base / causal / control 三类局部结果分别代表什么。

随后给两张表：

### 表1｜同 seed 整局

| seed | greedy | Qwen | DeepSeek | max Ante（各自） |
|---|---:|---:|---:|---|

### 表2｜局部

| 模型 | base | causal | control | overall |
|---|---:|---:|---:|---:|

最后只报告：
- outcome range 是否可用；
- local probe range 是否可用；
- C-PRED / C-INC：**未正式验证**；
- 下一步是否已经可以进入候选池扩展 + 多模型阶段。

不要以“tests passed”作为主结论。
