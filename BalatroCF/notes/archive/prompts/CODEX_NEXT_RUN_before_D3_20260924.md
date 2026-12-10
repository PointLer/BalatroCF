整理说明（2026-09-22）：本文件为唯一当前执行入口，正文按 v1.0 原文保留。科学方案为 EXPERIMENT_PLAN.md；新 run 采用 outputs/<run_id>/，本说明仅调整路径，不改变实验参数。原文中已提供 API 配置是待核验陈述，不代替轮换、provider 与付费授权证据。

# Balatro-CF｜CODEX_NEXT_RUN：D2 同条件双模型开发对照

**版本：v1.0 · 2026-09-22**  
**定位：C-Pilot-01 v2 的最新执行指令**  
**本文件是当前唯一的下一轮执行 Prompt。旧版运行 Prompt 只作历史记录，不再作为执行依据。**

---

## 0. 执行入口与文档优先级

请接续 MAIN 的 Balatro-CF 工作区执行本轮实验。

当前文档优先级：

1. `EXPERIMENT_PLAN.md`（若尚未重命名，则使用当前最新版 `Balatro_CF_C_Pilot01_Experimental_Plan_v2.md`）——唯一科学协议；
2. 本文件 `CODEX_NEXT_RUN.md`——唯一当前执行指令；
3. 最近一轮真实 `RUN_MANIFEST.md`、`MODEL_GAMEPLAY_REPORT.md`、`readiness.json`——当前证据；
4. 其他旧 Pilot / Prompt / supplemental 文档仅为历史材料，不得覆盖以上三类依据。

若根目录存在多个旧执行 Prompt：
- 不删除与历史 run 对应的证据；
- 将旧 Prompt 移入 `notes/archive/prompts/`，或确保其精确副本已保存在对应 `outputs/<run_id>/EXECUTION_PROMPT.md`；
- 根目录最终只保留一个当前 `CODEX_NEXT_RUN.md`；
- 不因整理文档修改实验数据、reference 或旧报告。

本轮不要重新讨论 B/C 定位。

---

## 1. 当前真实起点

先从实际产物核验以下用户报告；不能只复述摘要：

- 当前共享非商店控制器：`public_hand_heuristic_v2.0`；
- 控制器校准 N1 / N2 已报告 PASS；
- 校准 greedy 三个 seed 的最高 Ante 分别达到约 4 / 2 / 3，并进入商店；
- 本地被测模型为 `qwen2.5:7b`，Q4_K_M，Ollama；
- Qwen 已完成 9/9 局部 money 输入请求，均合法执行；
- Qwen 已完成 2 个真实整局开发试跑，累计 17 次真实商店模型请求，没有 greedy 接管；
- `reference_v2` 尚未完成：已有部分 point values，但正式局部质量尚未完全形成；
- 旧 Main、supplemental、旧 reference 与历史结果保持不变；
- C-PRED / C-INC 尚未正式验证；
- 用户本轮已提供可用的 DeepSeek API 配置，可用于新增被测模型。

若实际文件显示更晚结果，以有路径、时间和哈希的最新证据为准。

本轮不得重跑旧 20/20 fidelity，除非共享引擎/恢复/规范化语义发生变化。

---

## 2. 本轮研究目标

本轮只完成三个目标：

### D2-A｜完成可用于局部评分的 `reference_v2`
让旧 money 开发题在与完整游戏一致的 `public_hand_heuristic_v2.0` 非商店条件下获得可解释、可追溯的动作价值。

### D2-B｜同题比较 Qwen 与 DeepSeek 的局部 money 决策
在完全相同的 3 个开发题组、相同观察/动作接口、相同 reference 版本下得到两个真实模型的局部质量记录。

### D2-C｜同 seed 比较 greedy / Qwen / DeepSeek 的真实整局表现
在相同 non-shop 控制器与相同 dev seeds 上，记录真实整局表现、商店决策次数和推理成本。

**这仍是开发验证，不是正式 C-PRED / C-INC。**

本轮成功标准不是某个模型必须赢，也不是 DeepSeek 必须优于 Qwen。

---

## 3. 冻结与保护

新建：

```text
outputs/c_pilot_01/<new_run_id>/
```

保存：
- 当前源码 commit；若有未提交 patch，保存 patch/hash；
- 游戏、BalatroBot、模组、RPC、观察/动作 schema 指纹；
- `public_hand_heuristic_v2.0` 代码与配置哈希；
- Qwen adapter / prompt / generation 配置；
- DeepSeek adapter / prompt / generation 配置；
- 本轮 seed registry；
- 旧 Main / supplemental /旧 reference 的只读哈希。

本轮开始后：
- 不再调 `public_hand_heuristic_v2.0`；
- 不根据 Qwen / DeepSeek 输赢改 prompt；
- 不改主 outcome；
- 不修 Joker 第二 family；
- 不扩 60 题候选池；
- 不修改旧数据来让新结果一致。

若发现必须修改 non-shop 控制器才能正确运行：
停止正式 D2 比较，建立新控制器版本并重新走校准，不静默覆盖 `v2.0`。

---

## 4. DeepSeek 接入：先冻结一个模型配置

使用用户在当前 Codex 会话提供的 DeepSeek API 配置。

先通过实际可用接口确认：
- provider / base URL；
- 实际 model ID；
- API 协议；
- chat template / messages 格式；
- 是否启用 thinking；
- temperature / top_p；
- 最大输出长度；
- structured output / JSON 支持方式；
- token / usage / cost 返回字段。

本轮只冻结 **一个 DeepSeek 模型配置**，不得同时试多个 DeepSeek 模型后挑最好结果。

若用户提供的是 CC Switch 已配置端点，可以使用该已验证入口；
如果项目现有 OpenAI-compatible adapter 可直接连接，则优先复用现有 adapter。
不要为 DeepSeek 复制一整套新的 Agent 框架。

DeepSeek 与 Qwen 的**任务语义、公开观察、候选动作列表、输出 schema、错误规则必须一致**。
provider-specific chat template 可不同，但必须记录。

先做最多 2 个非计分连接 smoke：
- 返回模型身份/可用响应；
- 能解析一个合法结构化动作。

连接 smoke 也计入请求账本，但不计入后续局部评测样本。

若 DeepSeek 接入失败，继续完成 reference_v2 和 Qwen 可完成部分；
最终标记 `DEEPSEEK_ADAPTER_BLOCKED`，不要用别的模型冒充。

---

## 5. D2-A：完成 `reference_v2`

### 5.1 固定题组
沿用 D1 已经预先选择的 3 个 money 开发题组。
若其 ID 不清楚，从上轮 manifest 中恢复实际清单。
不得根据 Qwen / DeepSeek 表现换题。

每组：

```text
base
intervention
control
```

其中 control 复用 base 的真实动作价值。

### 5.2 reference 语义

建立独立版本：

```text
reference_id: money_ref_v2_nonshop_public_hand_v2
```

其非商店 continuation 必须与完整游戏冻结的 `public_hand_heuristic_v2.0` 一致。

后续商店 continuation 使用实际协议中已冻结的统一 reference shop policy；
不得使用受测的 Qwen 或 DeepSeek 作为自己的 reference。

继承已有：
- horizon；
- reward；
- action candidate generation；
- normalized regret / local-quality；
- tie / uncertainty；
- invalid action 处理。

不得为了本轮完成而缩短 horizon 或减少动作集合。

### 5.3 必须生成的动作级证据

对每个 base / intervention：
- 全部冻结候选动作；
- 每动作 point value；
- 有效 continuation 数；
- deterministic / stochastic 标志；
- continuation seed / randomness 来源；
- raw trajectory path；
- failure / truncation；
- uncertainty 解释。

如果在冻结条件下 reference 是确定性的：

```text
n_effective = 1
CI = N/A
reference_type = deterministic_conditional
```

这不构成失败，也不重复执行相同轨迹伪造 CI。

如果协议定义需要随机期望，则必须使用真实独立 continuation；
样本不足时记 `REFERENCE_UNCERTAIN`，不能补假 CI。

本轮 reference 总墙钟上限：**60 分钟**。
支持断点续跑和缓存，但只有 checkpoint + action + reference config 完全相同才可复用。

### D2-A Gate

至少 3 个题组中的 **2 个题组**具备：
- base 和 intervention 全部预定候选动作 point values；
- 清楚的有效样本/确定性说明；
- 可计算相同版本 local quality。

否则仍可运行整局，但局部模型比较只报告合法率/动作，不报告缺失题的质量。

---

## 6. D2-B：Qwen / DeepSeek 同题局部比较

### 6.1 逻辑设计

固定 3 个题组：

```text
3 groups × (base + intervention + control)
= 9 inputs
```

每个真实模型每个输入目标 **3 次独立请求**：

```text
9 × 3 = 27 requests / model
```

模型：
- `QWEN_LOCAL`：冻结的 `qwen2.5:7b` 配置；
- `DEEPSEEK_API`：本轮冻结的 DeepSeek 配置。

如果 D1 已有 Qwen 每输入 1 次请求，并且 observation bytes/hash、prompt、candidate action order、model revision、generation config 均与本轮完全一致，则可作为 repeat 0 复用，只补每输入 2 次。
否则重新建立 D2 请求，不把不一致历史数据混入重复统计。

DeepSeek 运行全部 3 repeats。

### 6.2 每次请求保存

```text
model_group
system_id
provider
model_id
case_id
variant (base/intervention/control)
repeat_id
observation_hash
candidate_actions_hash
raw_response
parsed_action
legal
executed
failure_reason
input_tokens
output_tokens
wall_time
cost
```

合法动作需从对应真实 checkpoint 执行一次并保存真实后继。

禁止：
- 非法输出自动改成 greedy；
- 解析失败自动重试到成功而删除第一次失败；
- base 与 intervention 使用不同动作列表；
- model 看到 pair/family/reference 标签。

允许明确记录一次基础设施重试，但原失败记录必须保留。

### 6.3 局部成绩

在 `reference_v2` 可用的题上分别输出：
- normalized regret；
- `local_quality = 1 - normalized_regret`；
- legal rate；
- execution rate；
- base/intervention/control 分开；
- 每题和每模型均值；
- repeat 间离散度；
- reference uncertain / tie 数。

另外描述：
- base → intervention 的动作是否改变；
- control 是否改变动作。

但本轮不把“发生 flip”本身解释成因果理解，也不做显著性宣称。

---

## 7. D2-C：greedy / Qwen / DeepSeek 同 seed 整局开发比较

### 7.1 冻结共同 dev seeds

在启动任何新 D2 完整游戏前登记 **3 个新的共同 dev seeds**：

```text
Z_D2_GAME = {z1, z2, z3}
```

要求：
- 不属于旧 Main / supplemental；
- 不属于 money candidate collection；
- 不属于 D1 controller calibration / Qwen trial；
- 不属于未来预留正式 eval；
- 按规范化 seed 去重。

这些 seed 从本轮起永久标记为 dev exposed。

不得看结果后换 seed。

### 7.2 三个系统

同一 `public_hand_heuristic_v2.0`：

1. `GREEDY_SHOP`
2. `QWEN_LOCAL`
3. `DEEPSEEK_API`

在相同 3 seeds 上各跑 1 局：

```text
3 systems × 3 seeds = 9 game attempts
```

运行顺序在开始前冻结；可以按 seed 轮转系统，避免时间顺序偏差。

### 7.3 每局规则

- 真实 start；
- Red Deck / White Stake，实际 live state 再核验；
- 同一观察/动作/stateless 商店接口；
- 同一个 non-shop controller；
- 不主动换 seed；
- 不因某模型表现差修改 prompt；
- 不让 greedy 接管 LLM 商店动作。

每局上限沿用已有冻结设置；
没有更严格设置时：

```text
max_state_transition_rpc = 1000
max_wall_time = 15 min
max_shop_model_requests = 50
```

先到即停止。

`truncated` / infrastructure failure 的主 Y 记缺失；
自然游戏失败不是 infrastructure error。

非法模型动作按冻结 harness 处理。
若当前 harness 规则仍不明确，D2 默认：

```text
agent_action_error → terminate attempt → Y missing
```

不得偷偷让 greedy 接管继续。

### 7.4 战绩记录

每局必须保存并最终展示：

```text
seed
system/model
provider
nonshop_version
deck
stake
max_ante_reached
final_blind
defeated_blinds
shops_entered
shop_decisions
model_requests
game_result
termination_reason
last_blind_score
last_blind_target
input_tokens
output_tokens
wall_time
api_cost
```

战绩首表直接用中文可读形式输出。

### 7.5 汇总

每个 system 分别报告：
- 3 个预定 game attempts；
- natural completions；
- missing Y / errors / truncations；
- mean defeated_blinds（只对有效 Y，并同时列有效分母）；
- median defeated_blinds；
- max Ante；
- shop decisions；
- total model calls；
- token / wall time / cost。

另外给 **同 seed 差值表**，例如：

```text
seed | greedy blinds | qwen blinds | deepseek blinds
```

本轮只有 3 seeds，结果仅作开发描述：
不得给模型排名稳定性、显著性或总体优越性结论。

---

## 8. 请求预算与停止条件

本轮新增模型请求上限：

```text
Qwen:     <= 120 new requests
DeepSeek: <= 120 new requests
```

包括：
- adapter smoke；
- 局部重复；
- 整局商店调用；
- 基础设施重试。

记录实际 token、费用和重试。

若某局达到 50 次 shop 请求，停止该局，不突破请求预算。

如果 DeepSeek API 费用或用户账户侧限制比本文件更严格，以实际更严格限制为准。

若额度不足以完成全部 3 seeds：
按预冻结 seed 顺序停止，不挑表现好的局；
报告 completed / planned。

---

## 9. 本轮禁止事项

不要：
- 修 Joker edition 第二 family；
- 继续调 non-shop v2.0；
- 扩展到 60 candidate pool；
- 运行正式 O-RAND / O-SELECT / CF-RAND / CF-SELECT；
- 用 2 个 LLM 模型拟合所谓跨模型预测器；
- 根据 DeepSeek / Qwen 结果改主指标；
- 用规则策略凑独立基础模型组；
- 把不同 prompt / temperature 当作独立基础模型；
- 覆盖旧 reference；
- 把 dev seeds 重新包装成未来确认性 eval。

---

## 10. 交付

在新 run 下集中交付：

```text
D2_REPORT.md
D2_GAMEPLAY_TABLE.csv
D2_SEED_PAIRED_COMPARISON.csv
D2_LOCAL_MODEL_RESULTS.csv
model_requests.jsonl
game_runs.jsonl
reference_v2_manifest.json
reference_v2_values.jsonl
systems_manifest.json
seed_registry_delta.json
cost_ledger.jsonl
readiness.json
RUN_MANIFEST.md
```

如部分任务失败，文件可以记录缺失状态，不生成假成功数据。

---

## 11. 最终回复格式

不要以“测试 XX passed”开头。

先回答：

1. DeepSeek 实际使用的 model ID 是什么？
2. Qwen / DeepSeek 分别完成多少局部请求，合法率和可评分题数是多少？
3. 三个共同 seed 上 greedy / Qwen / DeepSeek 各打到哪里、击败多少盲注？
4. 每个模型实际商店请求次数、token、耗时和费用是多少？
5. `reference_v2` 完成几题，确定性还是随机估计，哪些仍不确定？

第一张表必须是：

| seed | 系统 | 牌组/注色 | 最高底注 | 结束盲注 | 击败盲注 | 商店决策 | 结果 | 调用/成本 |
|---|---|---|---:|---|---:|---:|---|---|

第二张表：

| 模型 | 局部请求 | 合法率 | 可评分题组 | mean local quality | 整局有效分母 | mean defeated_blinds |
|---|---:|---:|---:|---:|---:|---:|

然后再说明：
- D2-A reference 状态；
- D2-B 局部数据状态；
- D2-C 整局数据状态；
- 下一步真实缺口。

状态只允许写实际达到的：
- `D2_REFERENCE_READY/PARTIAL`
- `D2_LOCAL_TWO_MODEL_READY/PARTIAL`
- `D2_GAME_TWO_MODEL_READY/PARTIAL`

**C-PRED / C-INC 继续写：未正式验证。**

如果 D2 完成，下一步才进入：
候选池扩展 + 至少 4 个真实基础模型组 + 正式留出预测实验。
