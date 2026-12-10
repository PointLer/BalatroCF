# CODEX_NEXT_RUN｜R1：反事实测量增量失效机制诊断

**项目：Engine-Grounded Counterfactual Probe Discovery for Compact Agent Evaluation**  
**输入：`R0_REPORT.md`（`R0-20261009-v3`）及其源码、`r0_protocol_lock.json`、完整原始输出**  
**性质：唯一 R1 执行 prompt；是 R0 后的窄范围方法诊断，不覆盖 `EXPERIMENT_PLAN.md`，不追改 R0 结果。**

## 0. 本轮为什么做，以及不能做什么

R0 已得到：O-RAND 在 12/24 状态响应预算下的 MAE 为 `0.01277/0.01085`；CF-GAMMA 为 `0.01938/0.01354`；CF-CRS 为 `0.01882/0.01631`。`CF-CRS − O-CRS` 为 `+0.00011/+0.00256`。因此本轮**不以“使 CF 获胜”为工程目标**。

本轮只回答三个可证伪问题：

1. **Coverage / occupancy：** 大 Gamma 候选是否主要落在未见策略很少访问、或对完整回报贡献小的状态／阶段／机制？
2. **Pair cost：** 相同 12/24 状态响应下，CF 只能覆盖 6/12 个独立 parent。输给普通题有多少可能只是不同 parent 的覆盖损失？
3. **Relational signal：** R0 的 pair 基本按两侧局部 quality 平均进入一维面板分数。这样是否没有测到“模型的动作分布因相对价值变化而作出适当响应”的关系信息？

唯一新增前瞻性检验：在**同一三阶段采购环境**中，按原公开参数 `kappa` 预先分层，验证以上诊断是否对机制强度稳健。**不建新模拟器、不调用 LLM、不运行 Balatro、不更换 reference 定义、不调参寻找正结果。**

## 1. 优先复用 R0 的真实代码和原始输出

读取工作区 `AGENTS.md`、当前 `EXPERIMENT_PLAN.md`、原 R0 执行 prompt、`R0_REPORT.md`、`r0_protocol_lock.json`、`RUN_MANIFEST.json`，以及 `confirm/` 下：

```
method_summary.csv
paired_method_differences.csv
compression_summary.csv
candidate_relations.jsonl
selected_panels.jsonl
predictions_before_labels.jsonl
prediction_results.csv
```

同时定位 policy manifest、策略精确状态响应、DP/occupancy oracle、原始候选表及现有评测脚本，保存代码提交/dirty 指纹。

**入口条件：** 这些文件不一定在项目根目录；从 R0 manifest 解析真实路径，不根据报告假设路径。若关键逐状态候选、策略响应或准确的选题列表缺失，先做不超过一次的确定性复现/导出；仍不能得到必要数据则报告 `R1_AUDIT_BLOCKED`，不要凭摘要臆造状态级结论，也不要临时换一套数据。

R0 原始配置、种子、指标及结果一律只读；R1 使用新输出命名空间：

```
outputs/egcpd/r1/<run_id>/
```

## 2. R1-A：先作**纯离线**机制诊断，不重新模拟

### A1. 核查预算、support 和实际 pair 使用方式

从原始代码而非名称确认：普通题输入数、CF pair 的两侧、每个面板的独立 parent 数、pair 内是否重复、动作 ID 对齐，以及 quality 计算、聚合顺序、CRS 特征、ridge 标准化／训练与缺失处理。

输出 `R0_MEASUREMENT_AUDIT.md`，至少明确：

- `CF-GAMMA` 的 6/12 个 parent 与 `O-RAND` 的 12/24 个 parent；是否存在跨 parent 的语义重复或阶段过度集中；
- `CF-CRS` 是否只使用 pair 两侧质量均值，是否实际使用了动作变化特征；**不可仅凭名称断言**；
- `O-RAND` 的随机面板跨批次波动、是否无意中覆盖了更多重要阶段；
- TRAIN-MEAN 较差是否主要反映留出组的真实 Y 差异；列出各保守组的 Y 范围、组间变异和预测残差，不把 100 折当 100 个独立模型族。

### A2. 真值与状态访问诊断

利用 R0 已有的**精确 DP／策略评估器**（必要时只加一个离线读取辅助函数）计算或读取：

- 每个 R0 候选 base/causal 在训练策略组下的分阶段平均访问概率；
- 每个候选的 `Gamma`、最优/近优动作、真实 reference regret、机制参数（特别是 `kappa`,`beta`）、阶段、资金；
- 强对比候选比例、被各选择器选中比例，以及实际不同 parent／阶段／机制覆盖；
- **仅作事后诊断**的留出策略访问率及局部策略差异。它们绝不可回流既有选题、训练或 R1 的确认选择器。

检查并复现完整任务的性能差异恒等式：

\[
V^*-V^\pi=\sum_t\mathbb E_{s\sim d_t^\pi,a\sim\pi}[V_t^*(s)-Q_t^*(s,a)].
\]

区分三个量：高 Gamma、在实际策略访问支持中、以及对长期价值差有贡献。不要把它们互相当作代理而不验证。若 R0 只有单个状态被引擎改造后合法，而在自然策略占用中为零，也需明确标记。

### A3. 形成三条**事先可观察**的诊断结论

用 `AUDIT_FINDINGS.csv` 输出每种方法所选题的：`unique_parents / visits_train / visits_test_posthoc / gamma / policy_response_dispersion / t / kappa / beta / effective_budget` 的汇总及原始可追踪键；说明上述三种失效解释是否有证据，而不是简单宣称某一解释已被证明。

如果已有原始 artifact 足以说明某处实现错误，修复必须另作 `R1_FIX_*` 版本，同时保留旧结果；**不得静默修补 R0 分数**。若 R0 数据结构不支持某项诊断，写 `NOT_OBSERVABLE`。

## 3. R1-B：冻结一个关系响应特征，检验“配对信息是否被丢弃”

R0 的主指标保留：每输入的 `quality(pi,s)`、pair 平均 quality、一维 ridge，原始所有比较方法保持原规格。**新增一个纯诊断性的一维 CF 关系特征**（不是新的正确性证书，也不是新定理）：

令两个分支具有同一语义动作集，Q 来自共同冻结的准确 DP，规则策略的精确动作分布为 \(p_0,p_1\)。令

\[
\Delta Q(a)=Q_1(a)-Q_0(a),\quad
\Delta p(a)=p_1(a)-p_0(a),\quad
R=\max_a\Delta Q(a)-\min_a\Delta Q(a).
\]

对 \(R>10^{-12}\)，定义

\[
S_{\rm rel}(\pi,c)=\frac12+\frac{\sum_a\Delta p(a)\Delta Q(a)}{2R}\in[0,1].
\]

对 \(R\le10^{-12}\)，记 `NO_REL_SIGNAL`，特征固定为 `0.5` 并计入分母。这个特征在 \(\Delta Q\) 加上共同平移时保持不变；它衡量动作概率是否往**因干预而相对改善的动作**移动。它**不代表模型在两个状态下均最优**，在稳定最优动作的题上尤其不能要求其为 1；必须同时展示该缺陷。

- `CF-GAMMA-MEAN`：同一选中 pair，原来 pair 双侧 quality 平均，一维 ridge。
- `CF-GAMMA-REL`：**完全相同的选中 pair**，取面板上的平均 \(S_{\rm rel}\)，同一个一维 ridge 与训练规则；不新增模型请求。
- `CF-RAND-MEAN / CF-RAND-REL`：同理共享所选 pair；用于检查关系特征而不是 Gamma 选题本身造成收益。
- `O-RAND` 及 `O-CRS`：保持 R0 强基线，不允许为了 CF 增加有利信息而削弱普通题的选择器。

禁止根据 R0 结果调节 `S_rel` 的系数、挑选不同组合、追加更多特征或重新调 ridge。`S_rel` 在真实LLM中需要对两状态的行为分布进行重复估计；R1 使用精确规则分布只是构念诊断，不可以宣称每状态调用一次LLM即可获得同样信息。

另外加入**预算不等但 parent 匹配**的诊断：

`O-MATCHED-BASE` 只测 `CF-GAMMA` 所选 6/12 个 pair 的 base（因此只付 6/12 次状态响应），使用相同一维 quality + ridge。它与 `CF-GAMMA-MEAN` 使用相同 parent，可以检查新增 causal 分支是否有边际测量价值；**不可把该比较宣称同预算公平**。

## 4. R1-C：只做一种冻结任务分布的前瞻性敏感性检验

**先写 `r1_protocol_lock.json` 并计算哈希，再生成任何新确认批次。** 不改 R0 的结果或结论。

从 R0 原有三阶段任务参数中，**仅按预定 `kappa` 分层**：

- `LOW_SYNERGY`：`kappa` 从 `{0,4}` 按固定均匀分布采样；
- `HIGH_SYNERGY`：`kappa` 从 `{8,12}` 按固定均匀分布采样。

`beta`、预算／商品目录、三阶段转移、公开信息、reward归一化、自然 parent 收集策略、候选 money 干预域、策略代码与参数、Q oracle、折分规则、预测器等**均保持 R0 原定义**。若现实代码无法独立设置这个参数而不改其他机制，应先报告不可行；不为凑结果另造增强版任务。

运行：

- 最多 **5 个 R1 开发批次**用于代码验证；不得用于选择最后报告哪种分布；
- 冻结后 **20 个新的独立确认批次**，LOW/HIGH 各 10 个，确认种子与 R0 完全隔离；
- 每批最多按 R0 同规则尝试获取 **48 个独立 parent**；所有失败、重复、候选拒绝都记账；
- 原 R0 的 **12／24 精确状态响应预算**：普通题 12/24 个输入，CF 6/12 对×2个输入；`O-MATCHED-BASE` 仅 6/12 个输入，单列成本；
- 按 R0 的5个保守策略组 leave-one-group-out，严格训练折选题与拟合。确认的留出 Y 在所有方法预测落盘后才能评分。

同批同折、同预算至少报告：`TRAIN-MEAN`、`O-RAND`、`O-CRS`、`CF-RAND-MEAN`、`CF-GAMMA-MEAN`、`CF-GAMMA-REL`、`CF-RAND-REL`、`O-MATCHED-BASE`。若 `CF-CRS`、`CF-OCC` 原实现可直接复用，可原样附上作历史对照，**不为它们重写选择器**。

主终点是**12响应预算下的未见规则组完整任务回报 MAE**。需事前标注：相对 `O-RAND`、相对`CF-GAMMA-MEAN`、相对`CF-RAND-MEAN`的配对差；24响应预算和LOW/HIGH差异为诊断性结果。分别报告LOW、HIGH、原权重合并（本设计各半），不得仅展示 CF 表现最好的分层。

**没有保证高 `kappa` 会提高强对比频率。** 用精确oracle报告两层中实际 Gamma 分布、有效pair占比和策略完整回报变异；如果强对比本来很稀少，应如实解释“没有待测机制差异”，不能动态重新采到足够正例。

## 5. 质量门槛、资源边界和结论规则

必须通过：

1. R0 不变性：R1 新代码没有改变原 R0 输出/配置；至少一项已知汇总从原产物可再现。
2. 动作 ID 对齐与 \(S_{rel}\in[0,1]\)；共同平移时 \(S_{rel}=0.5\)，策略动作分布不变时也为 0.5（含数值容差）。
3. `O-MATCHED-BASE` parent ID 与对应 CF 的 base 完全一致，且实际状态响应数只计一侧。
4. 完整任务 DP／policy evaluator 恒等式仍成立；测试策略的 Y/occupancy 无法影响训练折选题和预测参数。
5. 新 run 先预测后解封 Y；按独立批次重采样给出探索性区间，**同批5组holdout和同策略变体不充当独立环境重复**。

**执行上限：** R1 本地计算总墙钟30分钟；LLM/API请求0、Balatro新执行0。新代码只允许必要的特征与审计视图，禁止大规模架构重构、不建设新env、不改Balatro Lua/RPC、不要为了追求获胜新增第2/3个敏感性维度。超时保留全部配对完整批次并报告 `PARTIAL`，不选择好结果的批次。

结果解释遵循：

| 观察 | 允许结论 | 不能宣称 |
|---|---|---|
| CF-REL 比同题 CF-MEAN 好，但仍输 O-RAND | 关系特征可能有信息，但支付双输入成本尚不划算 | CF已经实现低成本增量 |
| CF 较 O-MATCHED-BASE 改善，但输 O-RAND | 新分支有局部边际信息，可能被 parent 多样性成本抵消 | 在等预算下CF更优 |
| 只有 HIGH_SYNERGY 改善 | 存在任务机制条件依赖；注明探索性小批次证据 | 普适测量优势 |
| CF 两个分层均不改善 | 当前有限策略族与任务下，桥接假设再次未获支持；转回发现/认证独立价值审查 | 继续通过调参“救”CF |
| 改动后所有方法都更差 | 任务分布变化的敏感性结果 | 实验失败而删除结果 |

## 6. 最终交付：一份结论清晰的 R1 报告

输出目录：`outputs/egcpd/r1/<run_id>/`。使用已有 R0 schema，必要时额外生成：

```
R1_REPORT.md
r1_protocol_lock.json
RUN_MANIFEST.json
R0_MEASUREMENT_AUDIT.md
AUDIT_FINDINGS.csv
r1_method_summary.csv
r1_paired_differences.csv
r1_coverage_support.csv
r1_relational_feature_checks.json
predictions_before_labels.jsonl
no_leakage_checks.json
```

相应证据在运行目录保存。最终先以 **200字内**回答：

1. R0 最可信的失效解释是什么、还有哪些无法区分？
2. 同parent的因果分支增加了多少信息？与增加独立parent相比呢？
3. 使用真正的动作变化特征而不是简单质量均值，是否改善长期预测？
4. 机制强度变化是否影响以上结果？
5. 下阶段应该优先投入**预算化发现/认证算法**、**改进评测目标覆盖**，还是谨慎转向 Balatro/LLM小规模测量？给一条证据驱动的建议，不自动执行下一阶段。

随后按方法×响应预算×LOW/HIGH列结果，包含各方法的有效独立parent数、真实状态响应预算、MAE、逐批差值、区间和完整成本。结果为负也应明确给出 `R1_NO_CF_INCREMENT`；诊断数据或新确认缺失应给 `R1_PARTIAL/NOT_EVALUABLE`，不可凭空报告胜出。

**最后一条：不要改项目标题和三项长期预期贡献；本轮只决定第三项的“测量桥梁”是否在控制条件下成立。**