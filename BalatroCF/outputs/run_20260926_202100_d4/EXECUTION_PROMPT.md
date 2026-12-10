# Balatro-CF｜CODEX_NEXT_RUN：D4 Probe-Pool Expansion & Model-Panel Freeze

**版本：v1.0 · 2026-09-25**  
**定位：C-Pilot-01 v2 的最新执行指令**  
**目标：在正式 C-PRED 之前，确认 money probe 的关系信息量、扩展候选池，并建立 ≥4 个真实基础模型组的可执行面板。**

---

## 0. 文档优先级

1. `EXPERIMENT_PLAN.md` / 当前 `Balatro_CF_C_Pilot01_Experimental_Plan_v2.md`：唯一科学协议；
2. 本文件：当前唯一 `CODEX_NEXT_RUN.md`；
3. 最新 D3 `RUN_MANIFEST.md`、`D3_REPORT.md`、`D3_LOCAL_CASE_BREAKDOWN.csv`、`D3_PAIRED_GAME_RESULTS.csv`：当前证据；
4. 其他旧 Prompt 仅作历史记录。

旧 Main / supplemental / historical reference 不修改。

---

## 1. 当前真实起点

先核对 D3 原始产物，不只复述摘要。

已报告：

- `deepseek-flash` 完成 27/27 局部请求与真实整局开发数据；
- Qwen2.5-7B 与 DeepSeek-flash 已有同题局部结果；
- D3 同 seed 整局：
  - D2G269A1: greedy 9 / Qwen 2 / DeepSeek 2 defeated blinds
  - D2G269A2: greedy 9 / Qwen 11 / DeepSeek 9
  - D2G269A3: greedy 8 / Qwen 8 / DeepSeek 12
- DeepSeek 12 defeated blinds = 最高到达 Ante 5，在 Ante 5 Small Blind 失败，不是 Ante 12，也不是标准通关；
- DeepSeek 局部：base≈0.6667, causal≈0.5597, control≈0.6667, overall≈0.6310；
- Qwen 局部：base≈0.7115, causal≈0.3907, control≈0.3924, overall≈0.4982；
- 当前 3 个开发 money groups 均没有 reference best-action flip；
- 当前 reference 为 deterministic conditional / `n_effective=1` 的情形需要按实际 manifest 核实；
- outcome range 已标记 usable；
- local probe range usable，但 causal 解释存在 `REFERENCE_WEAK` 警告；
- C-PRED / C-INC 未正式验证。

本轮不重跑已有 D3 游戏，不根据 D3 输赢调 controller、prompt 或模型。

---

## 2. 先核实 DeepSeek 实际推理配置

从 D2/D3 systems manifest 和原始请求中记录：

```text
provider
model_id
resolved_model/version
thinking.type
reasoning_effort
temperature
top_p
max_output_tokens
response_api/chat_api
```

主系统仍保留 D3 已冻结的 `deepseek-flash`，不追溯改写 D3。

若 D3 已使用 thinking=max：

- 不做额外 DeepSeek 能力敏感性实验。

若 D3 使用 non-thinking / low / high：

- 允许一个明确标记为 `DS_MAX_SENSITIVITY_ONLY` 的次要局部实验；
- 同一个 `deepseek-flash`，thinking enabled + reasoning_effort=max；
- 仅对 D3 同样的 3 groups × 3 variants × 3 repeats = 27 requests；
- 不跑新整局；
- 不把它算作独立基础模型组；
- 不把结果混入 D3 主结果或以后正式 held-out 主分析；
- 只用于回答“同一模型增加推理预算是否改变局部行为”。

如果当前 adapter 不支持该配置，记录，不为这项敏感性测试重构框架。

---

## 3. D4-A：把现有 12 个 money groups 全部升级到同一 reference_v2

目标：先判断 money family 本身有没有足够的 relational diversity，再决定是否值得扩到 60。

对现有 12 个已接受 money groups：

- 保留原 parent/base/causal/control；
- 使用冻结 `public_hand_heuristic_v2.0` 对齐的 `reference_v2`；
- 不修改题目 money 值；
- 不根据 Qwen / DeepSeek 结果删题；
- control 复用 base 的 engine value，但模型调用仍计成本；
- 保存全部候选动作 Q、有效样本和不确定性。

允许断点续跑、完全相同 config 的缓存复用。

不得：

- 缩短 horizon；
- 减少动作集合；
- 将 deterministic replay 重复计为独立样本；
- 为制造 best-action flip 修改干预大小。

输出：

```text
D4_REFERENCE12_MANIFEST.json
D4_REFERENCE12_VALUES.jsonl
```

---

## 4. D4-B：给 12 个 money groups 做关系信息量审计

这一步只使用 engine/reference，不使用任何被测模型结果。

每个 group 保存：

```text
group_id
base_best_action_set
causal_best_action_set
best_action_set_changed
base_top1_top2_gap
causal_top1_top2_gap
delta_top_gap
action_rank_order_base
action_rank_order_causal
rank_order_changed
near_tie_base
near_tie_causal
reference_uncertainty
legal_action_set_equal
```

按关系类型分类，但不只保留某一类：

```text
ORDER_CHANGE
MARGIN_SHIFT_SAME_BEST
STABLE_PREFERENCE
NEAR_TIE
REFERENCE_UNCERTAIN
```

分类阈值优先复用当前协议已有 near-optimal / tie 定义。
没有已冻结阈值时，连续输出 `delta_top_gap` 和 rank change，不临时挑阈值制造类别。

输出：

```text
D4_RELATIONAL_AUDIT_12.csv
D4_RELATIONAL_AUDIT.md
```

### Gate D4-R

如果 12/12 全部：

- `best_action_set_changed = false`
- 且 action ranking 全部相同

则停止大规模 money 扩展，状态：

```text
MONEY_RELATIONAL_SIGNAL_WEAK
```

此时只提出下一版 money transform / second-family 的协议建议，不直接修改规则并采 60 题。

如果至少观察到真实的 preference ordering / best-set 变化：

- 保留全部类别；
- 继续 D4-C。

这里不是要求所有 probe 都 flip，也不按 flip 筛选正式池。

---

## 5. D4-C：按原冻结生成规则扩展候选池

仅在 Gate D4-R 允许后执行。

先扩到：

```text
24 accepted money groups
```

再次生成关系审计。

若生成链、reference throughput 和关系类型均正常，则本轮允许继续扩到 v2 目标：

```text
60 accepted groups
max 100 attempted parents
>=10 seed clusters
>=2 frozen collector policies（若当前协议确实已有两种）
```

若第二 collector 尚未实现，不临时人工接管；记录实际 coverage。

每个 parent 记录完整 funnel：

```text
encountered
precheck_passed
attempted
branch_valid
reference_valid
accepted
rejection_reason
```

不得：

- 人工挑成功状态；
- 用模型分数决定是否入池；
- 只保存 action-flip 题；
- 重复同 parent 当独立 group；
- 放宽 purity/reference 门槛凑 60。

输出：

```text
data/c_pilot_01/d4_candidate_pool/
D4_CANDIDATE_MANIFEST.jsonl
D4_GENERATION_FUNNEL.csv
D4_RELATIONAL_DISTRIBUTION.csv
```

若最多100 attempted仍不足60，保留实际数量，不凑数。

---

## 6. D4-D：建立真实模型面板，不运行正式 benchmark

目标：为下一轮正式 C-PRED 准备至少 4 个不同基础模型 lineage。

现有：

```text
G1: Qwen2.5-7B local
G2: DeepSeek V4.1 Flash API
```

继续盘点：

- 用户已提供的 Tencent/元宝配置；
- 合作者工作站已有可用模型；
- 当前工作区已有其他 local/API endpoint。

只通过 provider 官方可发现接口和本地配置确定实际 model ID。
本轮每个新 provider 最多2次 adapter smoke，不跑正式 probe/game。

记录：

```text
model_group_id
provider
model_id
revision
base_model_lineage
local_or_api
thinking_mode
context
adapter
availability
authorized_budget
smoke_status
```

规则：

- 同一 DeepSeek 的 low/high/max 不算多个基础模型组；
- 同一 Qwen 的量化/温度/prompt 不算多个基础模型组；
- greedy/random 不算模型组；
- provider 不同也不自动等于 lineage 不同。

目标：

```text
>=4 executable base-model groups
```

不足时输出：

```text
MODEL_PANEL_<4
```

不为凑数下载未经授权的大模型或购买新服务。

输出：

```text
D4_MODEL_PANEL.json
D4_PROVIDER_INVENTORY.json
```

---

## 7. D4-E：冻结下一轮正式 C-PRED 设计，但不执行

只有候选池和模型面板足够时创建：

```text
F3_C_PRED_FREEZE_DRAFT.json
```

包含：

- candidate pool hash；
- model group IDs；
- `Z_collect / Z_dev / Z_eval` registry；
- main outcome = mean defeated_blinds；
- main budget = 90 calls；
- secondary budget = 180 calls；
- methods:
  - TRAIN-MEAN
  - O-RAND
  - O-SELECT/CRS
  - CF-RAND
  - CF-SELECT
- outer holdout = base-model group；
- selector/predictor only see train groups；
- predictor = frozen ridge rule；
- same nonshop controller；
- same shop observation/action interface；
- cost accounting；
- stopping rules。

本轮不发送正式 candidate response matrix，不运行正式20 eval seeds/system。

---

## 8. 对 DeepSeek 结果的解释边界

报告中明确：

- `deepseek-flash` 对应当前 DeepSeek V4.1 Flash；模型名含 Flash 不等于“小模型/弱模型”；
- D3 局部 overall 高于 Qwen 只是在3个开发组上的描述性现象；
- D3 整局三seed不足以形成稳定模型排名；
- greedy 在这些seed均值更高也不能说明规则策略总体强于DeepSeek；
- seed × model interaction 明显，需要正式共同 eval seeds；
- 当前 causal 题的主要问题不是“DeepSeek太弱”，而是3个开发题没有 reference best-action flip，因此关系证据较弱。

不得为追求更高分把主系统从 Flash 换成 Pro 后覆盖 D3。

---

## 9. 本轮请求/运行上限

正式模型 benchmark 请求：0。

允许：

```text
DS max sensitivity: <=27 requests（仅条件触发）
每个新增 provider adapter smoke: <=2 requests
```

候选生成/reference 属于环境计算，记录 wall time 和 environment steps。

不运行新 full-game 模型比较。

---

## 10. 本轮交付

```text
D4_REPORT.md
D4_REFERENCE12_MANIFEST.json
D4_REFERENCE12_VALUES.jsonl
D4_RELATIONAL_AUDIT_12.csv
D4_RELATIONAL_AUDIT.md
D4_CANDIDATE_MANIFEST.jsonl          # 若进入扩展
D4_GENERATION_FUNNEL.csv             # 若进入扩展
D4_RELATIONAL_DISTRIBUTION.csv       # 若进入扩展
D4_MODEL_PANEL.json
D4_PROVIDER_INVENTORY.json
D4_DS_REASONING_SENSITIVITY.csv      # 仅条件触发
F3_C_PRED_FREEZE_DRAFT.json          # 条件满足时
request_ledger_delta.jsonl
RUN_MANIFEST.md
readiness.json
```

---

## 11. 最终回复

先回答：

1. D3 的 `deepseek-flash` 实际 thinking / reasoning_effort 是什么？
2. 12 个 money groups 中：
   - best-action-set changed 有多少？
   - rank-order changed 有多少？
   - stable preference 有多少？
   - uncertain 有多少？
3. money relational signal 是否足够继续扩展？
4. 最终 accepted candidate pool 有多少，来自多少 seed cluster？
5. 当前有几个真正独立且可运行的基础模型组？
6. 是否达到下一轮正式 C-PRED 的启动条件？

状态使用：

```text
MONEY_RELATIONAL_SIGNAL_USABLE
MONEY_RELATIONAL_SIGNAL_WEAK
CANDIDATE_POOL_READY / PARTIAL
MODEL_PANEL_READY / <4
READY_FOR_FORMAL_C_PRED / NOT_READY
```

C-PRED / C-INC 本轮仍写：**未正式验证**。

不要用“测试多少 passed”代替这些研究问题。
