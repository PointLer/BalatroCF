> **[HISTORICAL / SUPERSEDED — 2026-12-11]**
> 本文档为 2026-10-07 围绕旧主线 `EGCPD` 编写的阶段实施补充，**已被替代**；完整归档副本见 [NEXT_PHASE_PLAN_20261007.md](notes/archive/protocols/NEXT_PHASE_PLAN_20261007.md)。
> 当前总体科学方案请查看 [EXPERIMENT_PLAN.md](EXPERIMENT_PLAN.md)（`CAEV-0.1`），当前唯一执行入口请查看 [CODEX_NEXT_RUN.md](CODEX_NEXT_RUN.md)。以下正文原样保留，仅作历史审计参考。

# Balatro-CF｜下一阶段目标与实验方法

> **固定主线：Engine-Grounded Counterfactual Probe Discovery for Compact Agent Evaluation。**
> 先不调用被测 LLM，研究怎样以有限引擎成本发现、认证并压缩具有真实决策权衡的测试；之后用未见 LLM 与独立整局结果验证测量价值。

**日期：2026-10-07｜性质：`EXPERIMENT_PLAN.md` 的阶段实施补充，不替换总体科学协议。**
**依据：** [P1]《当前工作汇报》、[P2] `EXPERIMENT_PLAN.md`、[P3]《Balatro 得分攻略 → Probe Discovery 机制卡库》。
**状态：** 本文件的新增方法、范围与门槛是下一阶段建议，尚非已实现算法或已取得结果。论文三项贡献不变。

---

## 1. 当前结论：经济路径已经存在，决策关系尚未认证

[P1] 报告：运行链已通，fidelity 20/20、experiment/watch 5/5一致；已有12个money groups；P001/P005/P009上有60条joint-purchase continuation，其中high分支30/30进行了第二次购买；又加入rank_greedy与immediate_score，取得36条RPC轨迹。

| 对象 | 当前报告能支持什么 | 不能推出什么 |
|---|---|---|
| P001 | 初步high/low为0.70243/0.05705；多策略实验报告random与immediate_score下差值约+0.619/+0.904，存在依赖情境的可执行经济路径 | 不能据此认证初始最佳动作应当改变；这些数来自不同报告口径，不能混为一次估计 |
| P005、P009 | high/low分别为0.02809/0.03524、0.01016/0.01816；该路径并非总能改善结果 | 原因尚未由摘要给出，不能直接归因为某张牌、某个控制器或reward错误 |
| rank_greedy | 报告认为其表现很差，不能承担有说服力的主reference | 策略弱不等于估计它的条件价值在数学上必然错误 |
| 全项目 | 当前瓶颈转向continuation与发现方法 | strong-pair、紧凑预测与LLM测量效度仍未验证 |

本轮最重要的区分：

```text
高资金分支结果更好                = 一个分支/机制结果差异
同一状态中动作a比动作b好            = 动作选择依据
两种资金状态下a与b的相对价值改变    = 反事实决策关系
这种关系可被可靠确认且发现成本低    = 我们要研究的核心方法
```

只看第二次购买发生或high-low差值，不能跨过后三层。

---

## 2. 接下来的总体目标

### 2.1 核心算法目标：无需LLM参与发现

输入真实可恢复环境、公开机制规则、有限合法干预域和预算；输出带有来源、动作价值、证据范围和成本的probe集合。

主要比较：**同样引擎成本下，经过独立核验的决策相关独立parent数量、误认证、未确定比例及覆盖。** 不以LLM是否答错作为第一阶段发现目标。

### 2.2 集合目标：先验证压缩保真，再验证长期预测

没有LLM响应时，可以根据机制覆盖与决策价值结构构建小面板，并用未参与选题的非LLM策略库检查压缩误差。这个结果只支持已声明策略库上的测量保真。

后来再验证：冻结小面板是否能预测未见LLM在独立seed上的长期平均游戏表现。这是文章作为agent evaluation方法的必要外部证据，不能降成随手补一张排行榜。

### 2.3 范围目标：小环境给真值，Balatro给真实性

- 可精确求解的有限资源环境：检验发现算法和认证是否正确、是否省查询。
- Balatro：检验同一发现框架能否在真实引擎中找到可解释关系。
- 后续独立LLM验证：检验目标模型上的预测与效率。

同一个小环境里的不同资源机制不算多个独立环境；Bull、Bootstraps等卡牌上下文也不是多个环境。多场景可以先从多机制做起，跨环境主张需要真实额外环境证据。

---

## 3. 为什么第一阶段不需要LLM，也不能完全没有策略

三个角色分开：

| 角色 | 第一阶段承担者 | 注意 |
|---|---|---|
| 发现器 | 规则驱动候选提议＋预算化引擎查询 | 不看被测LLM响应 |
| reference/验证器 | 小环境精确oracle；Balatro的明确固定continuation与真实执行 | 不称为全局最优，不能拿攻略直接做标签 |
| 测量对象 | 先用冻结的非LLM策略库做开发验证；之后换未见LLM | 非LLM策略库不算多个LLM模型组 |

**不引入LLM，不等于只能用random或按牌面大小排序。** 可以使用公开手牌计分、机制感知规则、有限深度规划与动态规划。它们是测量基础设施，不需要训练成世界级Balatro玩家。

LLM本身也不是reference真值。把一个更强LLM接进continuation，不能自动解决隐藏信息、短时域偏差或标签可靠性。

---

## 4. 先补完整Q矩阵：从路径效应到决策关系

对每个parent、每个预定资金分支、每个初始语义动作，在同一个reference配置下求值：

$$
Q_j^{\rho,H}(a),\quad j\in\{low,high\},\ a\in\mathcal A.
$$

必须记录实际H单位、reward分解、终止条件、后续商店与非商店策略；摘要未给出的参数从真实代码与manifest读取，不猜。

### 4.1 必须比较的量

$$
D(a,b)=[Q_{high}(a)-Q_{high}(b)]-[Q_{low}(a)-Q_{low}(b)],
$$

$$
r_j(a)=\max_bQ_j(b)-Q_j(a),\qquad
\Gamma=\min_a[r_{low}(a)+r_{high}(a)].
$$

- 相同最优动作不代表没有margin变化。
- high分支普遍更高不代表有选择变化。
- Gamma超过预定阈值可用于强对比子类，稳定和边际题仍保留，不强造flip。
- 只比较“购买路径”的high/low，缺少其他初始动作时，不认证strong-pair。

### 4.2 joint-purchase路径的关键检查

低/高分支须采用**同一个状态反馈continuation规则**。允许它因钱不同而采取不同后续动作；不允许通过读取branch标签，强行指定high再买一次、low不再买，再把差异全部归因于money。

若旧记录属于指定动作序列的机制实验，保留并准确标记；它不是错误，但应另生成适用于完整动作比较的Q。

若使用宏动作（例如“先买A再买B”），必须把其语义、预算不足时行为和成本作为另一接口版本，不能与原单步buy动作混用。

### 4.3 reference稳健性

先核对现有immediate_score的完整实现，再建立一个小而明确的mechanism-aware配置。二者对相同parent与初始动作分别评估；random/rank_greedy只保留为压力对照。

每个reference版本独立出证书。检查：两个版本是否都给出决策差异，**以及差异方向是否一致**。两者Gamma均大但推荐方向相反，仍然属于reference-dependent，不可声称统一正确答案。

多策略复核只覆盖被检查的策略集合，不证明所有合理策略都同意，也不消除隐藏未来偏差。

---

## 5. 把domain knowledge变成有限规则，而不是手工标准答案

### 5.1 首轮只选两条主机制

**优先：joint_purchase＋Bull资金计分。** Bootstraps做预先登记的备选机制；不要一次展开12张机制卡。

| 机制 | 候选parent | money取值线索 | 必须看到的真实后继 | 首轮主要风险 |
|---|---|---|---|---|
| joint_purchase | 两个商品分别可买，连续购买机会随预算改变 | 各商品价格、合计价格附近；先保证完整初始动作集合相同 | 首次消费、后续购买机会、两种增益真正影响计分/生存 | 后续策略被branch标签硬编码；只证明多花了钱 |
| Bull | 自然持有Bull、真实商店存在竞争购买 | 现金计分损失与新增能力的净收益边界 | 扣款→Bull贡献变化→新组件生效→实际计分与生存 | 所有动作都轻松过关；只在近似单手分上交叉 |
| Bootstraps（备选） | 自然持有Bootstraps | 实际价格与资金分档边界 | 扣款跨档→Mult变化→后续计分 | 买前买后档位等价；变化仅浮点噪声 |

Bull和Bootstraps机制源于已整理卡库[P3]；当前固定版必须本地核实，不把公开计算器当真实游戏oracle。[R4]

如果干预的仍是money，这些只是money family下的不同mechanism_context，不另计family数。

Vagabond与Flash Card暂缓：前者要具备Tarot生成及使用能力，后者涉及刷新库存与未知未来；在这些能力和信息条件未核实时，很容易再次测到控制器局限而不是模型决策。

### 5.2 最小机制接口

以下是建议的接口字段，不假定仓库已存在：

```yaml
mechanism_id: cash_to_score_bull
parent_predicate: natural_parent_with_supported_bull_context
intervention: money
candidate_domain: preregistered_legal_values
proposal_rule: score_tradeoff_boundary
initial_action_contract: same_canonical_semantic_set
expected_events:
  - purchase_debit
  - cash_dependent_scoring_effect
  - new_item_scoring_effect
  - blind_result
required_capabilities:
  - hand_pattern_scoring
  - bull_and_relevant_item_scoring
  - consistent_followup_shop_policy
label_source: engine_reference_only
```

机制库提供：在哪里找、改什么、看哪些事件、可能在哪里发生边界。最终动作价值必须由独立执行得到。

### 5.3 自然状态不足时如何处理

先检索已有轨迹和checkpoint，再按冻结策略进行有限自然采集。未找到相关Joker就报告该机制未覆盖，不能无限刷seed。

人工搭建、add生成或课程式初始化的状态可以作为独立的机制单元测试；必须标记constructed，只改变两分支共同的准备过程，不能冒充自然遇到的parent或进入自然产率分母。

---

## 6. reference只补“兑现机制”的能力，不重做最强游戏AI

第一版mechanism-aware reference只要求：

1. **牌型层：** 正确使用当前公开牌型等级与基础计分；支持明确的弃牌规则，不能只按牌面排序。
2. **Joker层：** 支持本次场景涉及的Bull/Bootstraps及竞争购买的效应，检查触发顺序；未支持效果有明确状态，不按0静默忽略。
3. **商店层：** 同一套固定、有限深度的买/留/后续购买规则，至少能兑现joint_purchase所需的第二步；所有初始动作后调用同一规则。

先用独立开发状态核对预测的即时分与实际结算，覆盖手牌与该机制，不根据哪个策略更容易产生Gamma来选reference。当前有限攻略近似分只用于提议/排序，除非证明为有效界，不可用于直接认证或排除候选。

不使用隐藏牌序、未来库存或branch标签指导continuation。需要预测未知未来时，只用已验证的公开信息条件采样；不存在该采样器时限制为确定性条件reference，不伪称公开信息最优。

引擎/恢复/规范化未变时复用已有fidelity，新增controller/reference需版本化；不重算无关旧实验，不原地覆盖已有Q。

---

## 7. 通用算法：候选优先级与证书优先级分开

延用总体策略的EGD-v0原型，不另发明一个研究名称。

```text
共享parent流
  → 机制匹配/随机合法提议
  → 便宜公开特征预筛与优先级
  → 引擎动作查询
  → 当前证书上下界
  → 认证 / 排除强对比 / 未确定
  → 独立确认
  → 去冗余与小面板
```

### 7.1 关键算法边界

- 机制规则可排序候选；不经真实执行不能赋强对比标签。
- 有效数值界允许提前停止；未经证明的近似打分只作优先级，不能提前宣布失败。
- 确定性完整state-action值取得后不重复采样缩统计区间。主动性在于查询哪个新状态/动作及共享base缓存。
- 随机环境需要满足假设的同时/anytime区间与独立确认流；用[R3]类工具，而不是循环看固定样本CI。
- 每个parent最多一个主强对比题计入产率，其余变换都算搜索成本。

### 7.2 四格对照

| 方法 | 候选策略 | 引擎预算分配 | 确认 |
|---|---|---|---|
| R-U | 随机合法提议 | 均匀 | 相同 |
| M-U | 机制提议 | 均匀 | 相同 |
| R-A | 随机合法提议 | 自适应 | 相同 |
| M-A / EGD-v0 | 机制提议 | 自适应 | 相同 |

共同parent流、可访问字段、合法域、reference、阈值、确认规则与引擎预算一致。各方法都可用同一缓存。M-A相对M-U才隔离出“调度”的收益；只赢R-U不能全部归为自适应算法。

若上下文过滤使接受分布不同，区分：共同支持集上的方法比较，以及从共同自然轨迹流启动的端到端产率。自然寻找parent的失败/时间也计入后者。

### 7.3 第一阶段主指标

- 已独立核验的strong-contrast独立parent数 / 引擎状态转移或查询预算；
- 达到同样正确证书数所需成本；
- 精确oracle下的误认证、漏发现及未确定比例；
- 机制覆盖、不同parent/trajectory覆盖；
- reference-sensitive比例；
- 候选采集、查询、缓存、确认、压缩各阶段时间和资源账。

Balatro没有全池真值时不报告绝对recall/全局误认证率；只报告被核验范围下的证书与复核结果。算法不需要LLM参与就可以在小环境被客观评价。[R1]

---

## 8. 小环境先走完整算法，不再当一次手工例子的fixture

复用总体方案的有限两阶段资源环境。首轮至少覆盖：连续采购、现金参与收益、离散资金阈值；混入稳定、共同平移和近似平局实例。

- 状态、动作、真实未来分布和目标独立定义并冻结。
- 真值由穷举/动态规划对正确信息条件下的未来求和。
- oracle只用于独立评估；算法通过相同查询接口获取信息。若允许某算法读取转移模型，其他方法得到相同信息，内部规划查询也计账。
- 一个手算翻转例子只校验代码；效果比较使用独立生成的多个批次，不只选正例。
- 初始24个候选/批次、10个独立开发批次；这些是开发规模，不是统计充分性。
- 随机版的gamma、delta、回报归一化和预算按总体计划先锁定。依据独立开发噪声做预算可行性规划；若保守区间在预算下始终无法分类，报告预算/精度不匹配，不事后放松阈值来“成功”。
- 确定性/随机两种模式分别比较R-U、M-U、R-A、M-A；不把确定性重复误算成随机样本。

第二个场景用同一query/candidate/certificate接口，不为每个机制写一套隐藏的专用认证器。

---

## 9. 无LLM时，小题集如何先验证

第一轮不使用需要LLM校准成绩的CRS。先冻结一个简单机制/决策特征覆盖选择器，并与随机、按机制分层、只取最大Gamma比较。

可用特征：机制标签、语义最佳动作、原始/统一尺度动作差值、Gamma、资金与预算边界的相对位置、所需机制链长度、reference依赖标记。不同动作空间须明确特征映射，不凭列位置拼接。

先形成4/8/12题组面板；池不足则只用可支持预算，不重复样本凑题。近重复parent不能被多个状态分支重复计数。

建立小型非LLM策略库：随机、已定义的即时收益规则、有限前瞻，以及在固定规则上禁用资金计分/第二步购买考虑的版本。全部版本在看到验证题前冻结，未实现的策略如实列缺失。

面板选择不使用验证策略的响应或整局成绩。分别检查：

1. 小面板分数能否近似冻结大题池的目标分数；
2. 能否识别已知策略修改导致的行为差异；
3. 保留机制覆盖是否比简单追求最大Gamma更有用。

这里的分数目标、权重、预算与缺失处理需要固定。只选困难题后直接平均，不自动是自然游戏能力的无偏估计。[R2]

此阶段只称“结构与非LLM策略库上的压缩保真”；不声称对LLM泛化。参考策略本身得分好可能是定义使然，不能拿它当独立验证成功。

---

## 10. 下一轮实际范围：两个并行工作包

### MAIN｜A包：决策矩阵与一个新机制

**A1：** 核对P001/P005/P009现有全部轨迹；在同一个实际reference版本下补齐low/high × 全部冻结初始动作的Q矩阵，计算D、Gamma、最佳/近优集合及共同平移分量。旧36条轨迹不自动等于需要的矩阵，按键核实、能复用就复用。

**A2：** 查看high/low是否采用同一反馈continuation。已指定joint-purchase路径仅作为机制证据；如需改规则，单独版本、各动作一致。

**A3：** 注册joint_purchase与Bull机制接口。先检索已有自然parent；Bull缺失时按预定规则有限采集，Bootstraps仅作为运行前已声明的备选，不看效果后挑赢家。

**A4：** 最多加入3个新自然parent，每个最多3个预定money变换；保留全部拒绝与稳定关系。先用已核实immediate_score，再对预定主对比用校准后的机制感知reference复核。scope改变须记录。

**建议工程上限：** 新增reference动作分支总计108条或执行60分钟，先到停止；采集单列最多12个collector-game job或60分钟，先到停止；更严格已有授权优先。全动作集合不因上限减少，没算完记未确定。无LLM调用，不重做整套RPC/fidelity，不修Joker identity。

A包必须交付的主表：

| parent/机制 | low各动作Q | high各动作Q | 参考策略 | Gamma/D | 两态推荐 | 真实触发事件 | 限定/状态 |
|---|---|---|---|---|---|---|---|

### COLLAB｜B包：精确环境中的发现算法比较

复用共享定义和已有工具，实现有限资源环境、独立oracle、R-U/M-U/R-A/M-A，并在24候选×10开发批次比较正确发现数—查询成本。先验证采样器、证书、缓存和成本口径，再扩大。

同时准备面板选择与非LLM验证策略的接口；不要先训练复杂IRT或为了凑模型数运行LLM。

A/B共享候选、query、证书与成本schema；B不复制MAIN的Balatro RPC/恢复系统；A不等待B先训练一个强Agent。

---

## 11. 验收与阶段转换

| 阶段 | 允许进入下一阶段的证据 | 不要求 |
|---|---|---|
| 机制与reference | 完整Q矩阵、真实机制、信息条件明确、能区分环境分支效应与动作关系 | LLM出错、控制器通关 |
| 发现算法 | 独立任务上正确产率/成本及错误分析，能隔离机制先验与调度贡献 | 所有方法必须败给EGD |
| 小面板 | 相比可比基线保留覆盖和策略差异，报告压缩误差 | 现在就证明所有LLM能力 |
| LLM外部验证 | 冻结方法、面板、模型组与eval seeds，测局部损失、完整游戏Y和成本 | LLM必须达到人类巅峰 |

若只有P001在某个固定rho下有效：保留条件结果，不能宣称机制普遍有效。
若近优/强对比关系出现但主动方法不省成本：支持题目构造，不支持高效发现增量。
若小面板保留非LLM策略分数但LLM长期预测失败：不能把LLM阶段降成可有可无的演示。
若没有Bull自然parent：报告该机制尚未覆盖，小环境与既有joint_purchase仍可推进。

---

## 12. 下一份工作汇报的六个必答问题

1. P001的高低资金差，是否确实导致至少两个初始动作的相对价值变化？完整矩阵是什么？
2. P005/P009不改善的原因，有哪些真实轨迹证据，哪些仍只是猜测？
3. 域知识新增了哪些可执行parent过滤器、取值规则与能力检查，而不只是写了攻略说明？
4. 同一批候选上，R-U/M-U/R-A/M-A分别花多少引擎成本找到多少被独立核验的题？
5. 小面板压缩的目标是什么，验证策略是否未参与选题？
6. 当前哪些是引擎条件认证、哪些是精确真值证据、哪些LLM/长期效度仍未测试？

**最终研究故事：机制先验帮助找到可能存在机会成本变化的地方；统一发现器决定把引擎预算花在哪里；独立验证给出有条件且可靠的决策证据；紧凑选择保留有用差异；未见LLM和独立完整任务验证其测量价值。**

---

## 资料与来源

### 项目依据

- [P1] `当前工作汇报.md`：已完成、结论、任务拆分。本文高/低value与多策略结果仅依此汇报；未独立取得其链接中的完整raw traces。
- [P2] `EXPERIMENT_PLAN.md`，EGCPD-1.0：第3—8节的定义、reference类型、四格发现对照、精确资源环境及外部验证。
- [P3] `Balatro_CF_Scoring_Strategies_Probe_Catalog.md`：S01 Bull、S02 Bootstraps、S03 Vagabond、S04 Flash Card。机制卡为候选先验，仍需固定版引擎验证。

### 本轮核验的公开原始资料

- [R1] Garivier, A. & Kaufmann, E. **Optimal Best Arm Identification with Fixed Confidence.** COLT, 2016. 固定置信度的采样分配与停止；不是现成的反事实发现保证。`https://proceedings.mlr.press/v49/garivier16a.html`
- [R2] Kossen, J., Farquhar, S., Gal, Y. & Rainforth, T. **Active Testing: Sample-Efficient Model Evaluation.** ICML, 2021. 主动测试与选择偏差；不自动保证局部题预测完整游戏。`https://proceedings.mlr.press/v139/kossen21a.html`
- [R3] Howard, S. R., Ramdas, A., McAuliffe, J. & Sekhon, J. **Time-uniform, nonparametric, nonasymptotic confidence sequences.** Annals of Statistics, 2021. 自适应观察/停止下的置信工具；须满足适用假设。`https://arxiv.org/abs/1810.08240`
- [R4] EFHIII. **Balatro Calculator.** 作者README描述单手计分与最高计分出牌计算，同时说明部分Joker可能不正确。可辅助实现/预筛，不能替代引擎认证。`https://github.com/EFHIII/balatro-calculator`
- [R5] Maia Polo, F. et al. **tinyBenchmarks: evaluating LLMs with fewer examples.** ICML, 2024. 小题集复现大型基准的参考；并非对任意长期策略价值的理论保证。`https://proceedings.mlr.press/v235/maia-polo24a.html`

查阅日期：2026-10-07。新增实验建议不视为上述文献或当前项目已证明的结论。
