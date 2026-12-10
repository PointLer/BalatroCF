# Balatro-CF｜CODEX_NEXT_RUN

**当前任务：D6 — money 生成器动作域修复与最小 continuation 复核**  
**制定日期：2026-09-27｜执行对象：MAIN / Codex**  
**本文件顶部最新 D7 指令覆盖下方保留的 D5/D6 历史正文；D5/D6、Main frozen、旧 supplemental、reference 和 raw logs 只读。**

## D7 当前执行指令：多 parent money decision-probe 验证

D6e 已在 P001/P005 证明联合购买阈值可改变真实第二购买可行性，但样本不足以检验模型。现在扩展到原始 12 个 parent，不新增 seed，不修改主 benchmark。

1. 新建独立 run，保存本指令快照、hash、版本和预算。读取 D4 12 个 parent 的原始 shop/voucher/pack 状态。
2. 对每个 parent 固定规则：读取 voucher 价格 V=10 和最便宜可购买 shop Joker 价格 J；目标阈值 T=V+J。候选 low=T−1、high=T+1；若搜索范围或初始动作域不满足，则保留拒绝原因，不手调金额。
3. 只有 low/high 与原 parent 完整可见动作投影相同才入选。完整投影至少包括 next_round、shop card、voucher、pack、reroll；pack 内部动作未展开必须单列限制。
4. 对每个入选 pair，从共同 root 分别设置 low/high，执行真实序列：买 voucher → 记录余额 → 尝试买预先登记的最便宜 shop Joker（购买后按引擎实际 index 重映射）。保存全部 state hash、动作、参数、返回值和执行结果。
5. 目标：至少 8 个有效 pair，覆盖至少 3 个 seed cluster、至少 Ante 2/3/4；若 12 个 parent 中有更多则全部保留。只有实际出现 low 不可/high 可的 engine-level 第二购买差异，才记 `TRADEOFF_VERIFIED`。
6. 这只是 decision-probe construction，不运行 LLM、不计算主 reference Q、不改评分。通过标准：≥8 个 pair、动作域全相等、连续购买日志完整、失败原因可解释。未达到则继续修订候选规则，但不得根据模型成绩选题。

输出：`D7_TRANSFORM_PLAN.json`、`D7_TRADEOFF_PROBES.jsonl`、`D7_REPORT.md`、`RUN_MANIFEST.md`、`readiness.json`。状态只能为 `DECISION_PROBE_READY` 或 `PROBE_REVISE`。C-PRED/C-INC 仍未验证。

---

## D6 当前执行指令（唯一有效入口）

D5 已真实执行 18 条 H=2 rollout，但脚本只读取 `shop.cards`，没有把 voucher、pack、reroll 纳入价格与动作域预检；P009 新分支相对原 parent 丢失可购买 voucher。本轮先修正测量接线与资格判断，不运行模型、不扩题库、不修改评分、非商店控制器或 Joker family。

1. 新建 `outputs/c_pilot_01/<run_id>/`，保存本节快照、SHA-256、命令、工作目录、源码指纹和预算；核对 D5 报告、`D5_BRANCH_AUDIT.json`、三 parent 原始状态和 D4 protection manifest。环境指纹未变时不重跑 D5 的 18 条 rollout。
2. 仅用 P001/P005/P009 共同 root，审计完整可见 shop 语义投影：`next_round`、shop card、voucher、pack、reroll；记录 cost、slot/availability 条件、Lua endpoint、原始 state hash。pack 内部选择未展开时标记未展开，不假称完整枚举。
3. 比较原 root、low、high 三者投影；只有 low/high 均与原 root 相同才记 `SAME_INITIAL_ACTION_DOMAIN`，否则记 `FEASIBILITY_BOUNDARY`，不得裁剪动作制造相等。
4. 将新规则版本化为 `money_tradeoff_dev_v2_1_domain_complete`，覆盖所有可见购买区域；候选/排除原因在任何新 Q 前落盘。最多做六个 engine setter/save/load smoke；P009 这类失去 voucher 的分支不得进入 Q。默认不跑新 reference。
5. 记录现有 H=2 的停止语义、SHOP 固定 `next_round`、reward 和利息/后续购买位置；如需改变 continuation，只提交不执行的 amendment，不改主 reference。

限额：新模型请求和完整模型游戏均为0；不重跑 D5 rollout；新状态最多6个；不修改 frozen cases、reference、评分、prompt、seed 或 C-PRED/C-INC 协议。输出至少包括 `EXECUTION_PROMPT.md`、`RUN_MANIFEST.md`、`ACTION_DOMAIN_AUDIT.json`、`D6_TRANSFORM_PLAN.json`、`readiness.json`、`D6_REPORT.md`。状态只能为 `DOMAIN_AUDIT_READY` 或 `DOMAIN_REVISE`。下方 D5 正文仅作历史追溯。

---

## 0. 这轮必须回答什么

D4 已完成参考值计算，但 12 个“加钱”题组没有改变最佳动作集合或完整排序。本轮不要再用更强模型回答同样的题，也不要直接扩到 60 题。

**目标：区分“改钱没触及实际决策权衡”“reference/延续策略没体现经济后果”“分支/评分接线有问题”，然后执行一次有上限的新 money 变换开发试验。**

C 主线、商店策略测量对象、正式 outcome、选择器、90/180-call 预算保持不变。

先保存本指令快照到新 run 的 `EXECUTION_PROMPT.md`，记录来源与哈希。旧运行指令只作历史材料。执行文件缺失时，本消息的完整指令可作为依据，不回退旧 H3。

### 本轮的明确调整

- D4 暂停大规模扩采的决定保留；不追溯改判 D4。
- “没有最佳动作翻转”不是所有 probe 无效、或 C-PRED 不可能的充分条件。
- 本轮允许**另立开发版 money 取值规则**，也允许一个明确隔离的 horizon 敏感性诊断；不覆盖原生成规则、原 reference 或原候选池。
- 新变换依据游戏机制与公开状态选取，不读取被测模型的表现来找题。
- 所有 D5 状态与结果属于开发探索，不计入新的确认性样本。

## 1. 先读实际文件与代码

优先读取当前 `EXPERIMENT_PLAN.md`、D4 的实际 run manifest，以及：

```text
D4_REPORT.md
D4_RELATIONAL_AUDIT_12.csv
D4_REFERENCE12_VALUES.jsonl / 实际对应数值文件
D4_REFERENCE12_MANIFEST.json / 实际对应 manifest
money generator 与 setter/save/load 实现
reference reward / horizon / continuation / cache 实现
public_hand_heuristic_v2.0
scoring / legal-action enumeration / normalization
```

D4 报告的起点：12 组、24 个 base/causal 状态、72 个动作分支；18 个缓存复用、54 个 live 执行；Horizon=2，deterministic conditional，n_effective=1；12 组最佳集合和排序均不变。报告称存在小幅数值变化，但 near-tie 未评估，不能据摘要把所有原始差值写成精确零。

先核对原始资料。CSV、数值或代码缺失时说明具体路径和缺项，不从摘要反推 Q。

新建 `outputs/c_pilot_01/<new_run_id>/`。旧 Main/supplemental、D4、旧候选/reference 和历史结果只读。保存源码/配置指纹；不自动 push/merge，不替合作者重写普通选题模块。

引擎、共享恢复/规范化未变化时复用已验证 fidelity，仅做最小 live 检查。确需改变共享语义则版本化并先验证受影响范围；本轮不重装升级环境、不修 Joker、不调非商店策略。

## 2. A：先从已有数据分辨“整体抬升”和“相对价值变化”

不新增模型请求，不默认重跑全部 72 个分支。

### 2.1 打印一份能核查的 reference 合同

从实际代码/配置给出：

- money_base、money_causal、实际增量与生成规则；
- H=2 的单位与真正停止事件：究竟数 blind、回合还是动作；
- reward 的准确公式、分项/权重与终止分支；不能只写“score”；
- 后续商店策略、非商店策略的实际入口与配置；
- reference 是否继续执行后续商店决策、会不会使用剩余资金；
- 每状态实际被评估的动作集合及生成规则：完整 legal set 还是固定子集；
- engine 快照、公开观察、动作与 cache key 的对应关系。

D4 的 72/24 只说明平均每状态三个已评估动作，不能据此宣称它们覆盖了完整游戏动作空间。

### 2.2 对每组、每个对齐动作输出原始 Q

```text
q0(a) = Q(base, a)
q1(a) = Q(causal, a)
delta(a) = q1(a) - q0(a)
D(a,b) = [q1(a)-q1(b)] - [q0(a)-q0(b)]
relative_shift_range = max_a delta(a) - min_a delta(a)
```

这些是诊断量，不是新的 benchmark 分数。

如果所有动作的 delta 相同，只说明增加资金对 Q 表现为共同偏移；不能说决策偏好已经响应。如果排序不变但 D 非零，保留其数值、量纲和相对原动作差距的大小，不能仅凭不翻转抹掉该变化。

优先复用已有数值容差；没有预设的决策近优阈值就输出连续值/精确并列，不事后找阈值宣布“信号强”。浮点比较容差与科学效应门槛分开。

检查单调缩放、归一化、round/clamp 是否隐藏相对变化。分析 raw Q 与 normalized quality 两层；不修改原评分公式。

### 2.3 按固定规则检查三组执行轨迹

按 Ante 2/3/4 各取最小 group_id，不足则按 group_id 补齐；此规则与模型表现无关。

核查：

1. 恢复后、首动作前实际 money 是否为目标值，动作是否执行到正确对象；
2. 多出的资金在后续哪里进入了消费、结算或其他机制；
3. 两分支何时首次出现超出 money 数值本身的后继差异；
4. reference shop policy 是否实际调用，有无完全不花钱/提前退出等固定行为；
5. 差异是否发生在 horizon 截断之后，或者发生了但 reward 根本不记录；
6. 是否错误复用 checkpoint/cache、复用旧 reference ID、对齐错动作。

既有 cache 报告通过不能代替逐项核实，但也不要预设它有 bug。

结论分为：已证实 / 现有证据支持但未排除替代解释 / 未知。发现可影响全局评分或恢复的 bug 时隔离该范围，只提交最小修复与受影响重算清单，不在不可信基础上继续下面的搜索。

## 3. B：执行一个机制驱动的 money 新规则，不等于“手工造正确答案”

A 没有发现阻塞性接线问题时，继续实际实施本节；不要只写下一轮建议。

仅复用 A 预定的三个旧开发 parent，**最多构造三组新配对、六个新 money 状态**。不用新 seed，不修改手牌/Joker/商店库存，不以模型输出选值。新 ID 使用 `DEV-D5-`，不得覆盖 `CP1-`。

### 3.1 在任何新 Q 计算前固定构造规则

采用 `money_tradeoff_dev_v2`：从“单向加一点钱”改为“在相同初始动作集合内，围绕公开经济约束选择较低/较高资金”。

默认候选规则如下，先核实本地机制能否支持：

1. 从该 parent 的公开状态取得可见正价格；C 为最大正价格，m0 为原 money。价格集合不明或 C 不存在则记录不可构造，不任意填数。
2. 搜索范围固定为正整数 `[max(1, m0-2C), m0+2C]`；不看 Q 后扩大范围。
3. 仅列出本地代码可证实的公开经济阈值：当前可见单次购买、两次可顺序执行的购买总成本，以及无需新增复杂实现即可核实的经济结算阈值。不要猜利息常数/条件。
4. 候选金额为范围内的 m0、范围端点，以及上述阈值附近的合法整数。用当前公共规则作便宜预检。
5. 优先选一对位于“后续联合消费/结算阈值”两侧且初始语义动作集合都等于原 parent 的金额；有多对，按金额差最小、再阈值类型/稳定 ID 排序。无法覆盖此类阈值时，可取相同初始动作集合内的最低/最高候选金额，标记为 `RANGE_ONLY`。
6. 每 parent 只选择一对。选择清单、候选/排除原因、规则和参数先落盘，再运行 engine/reference。选定配对 live 校验失败就保留失败，本轮不继续搜到成功。

“两个东西单独都买得起，但低资金分支无法连续买两个”只是该规则的机制假设，必须由实际状态、slot 与动作规则确认，不把它预设为必然能翻转最佳动作。

### 3.2 分支与信息边界

- 从共同 root 分别构造 low/high 状态；两者均保存/恢复并验证真实 money。
- **只要求决策起点的语义动作集合一致。** 因钱不同而造成后续可购买性、选择、结算结果不同，可以是预期的机制效应，不能把所有后继差异都当污染剔除。
- 未授权的其他起点字段差异继续拒绝。若用了受限动作子集，保存完整可见 legal 集与评估子集两套哈希，不能只通过裁剪列表假装动作可行性相同。
- 若初始 legal 集确实变化，单列 `FEASIBILITY_BOUNDARY`，不进入相同动作主比较。
- 普通对照必须对应这组真实 low/base 状态，而不是未修改 root。
- 控制表示复用已有规则；本轮不调用模型测试 control，control 的 reference 复用 base。
- 引擎接受不等于自然可达：无法论证的分支标 `REACHABILITY_UNVERIFIED`，仅为机制诊断，不报正式可纳入。

### 3.3 用原 reference 条件比较

首先仍用冻结的 H=2、原 reward、原 reference shop policy 与 `public_hand_heuristic_v2.0`，评估全部预定候选动作。

保存每组的 Q、D、排序、后续资金使用、首个分歧事件和轨迹。没有翻转也保留；不得挑出翻转例子作为新池，把其余隐藏。

H=2 的新增动作 rollout **最多24条，含失败与重试**。冻结全部动作的执行次序，单个状态若不能完成全部预定动作则标 partial，不以已跑子集的 argmax 冒充完整最佳动作。D4 已知每状态动作数较少，但不要按“必须只有3个动作”改接口。

## 4. C：必要时做一次 horizon 敏感性，不改主 reference

仅当 B 的完整 H=2 配对仍未产生超出已说明数值容差的相对价值变化，且执行轨迹提示有关经济后果可能在截断后发生时，启动本节。

取 B 中按 group_id 排序的第一组完整配对，不按“看起来最有希望”选。

- 若 A 已确认 H 是一个可直接延长的完整语义计量单位，创建 `reference_d5_h4_diagnostic`，只把 H 从2改为4。
- 同一配对、同一 reward、同一 shop/nonshop 策略与动作集合；最多新增6条动作 rollout。预算无法覆盖全部动作则标 partial，不能删动作。
- 不改成每单位时间归一化的新 reward，不把 H2/H4 的绝对 Q 直接相减当因果增量；比较各自条件下的动作排序与相对差异，并说明尺度变化。
- 单位/终止语义不清、需改引擎或代码不支持薄配置切换，则本节不执行，记录具体原因。
- H4 只用于判断时间截断是否解释现象；不取代原 reference，不把旧模型得分覆盖为“新版更好”。

如果 A 已能证明 reference 策略或 reward 在该执行路径下根本没有相关经济依赖，不机械延长 horizon。给出代码与轨迹依据，提交下一版 reference/continuation 的最小方案即可。

## 5. 本轮预算与禁止事项

- 新增被测模型推理：**0次**；不跑 DeepSeek max，不换更强模型。
- 新增完整模型游戏：0局；不补第4模型，不把它作为本轮阻塞。
- 新增父状态：0；新配对最多3组，只复用预定开发 parent。
- H2 新动作 rollout最多24条；H4诊断最多6条；重试纳入上限。
- 全部新增 engine/reference 执行墙钟累计上限60分钟，或已有更严格额度，先到即停；支持精确缓存/断点，不靠延长时间凑成功。
- 排序未变化不是理由去偷偷加预算/改阈值/改值；同一确定性轨迹不制造重复统计样本。
- 不修第二family、不改非商店策略、不重写评分、不运行 C-PRED/C-INC、不直接扩24/60题。

涉及新开发变换与 H4 诊断的差异记录在本轮报告的 amendment 节；不另起根目录实验大纲。

## 6. 交付和下一步判断

集中输出：

```text
D5_REPORT.md                         # 含 amendment、reference合同、根因证据和后续决策
D5_OLD12_VALUE_DIFFERENCES.csv      # 原始Q、delta、pairwise D、排序与数值说明
D5_TRANSFORM_PLAN.json             # 新Q执行前保存的三个parent及取值规则/排除原因
D5_BRANCH_RESULTS.jsonl            # 所有新配对、失败/partial、H2/H4及原始轨迹索引
RUN_MANIFEST.md
readiness.json
```

报告不要以测试数量开头。先给一张表：

| parent | 原money→原causal | 新low/high | 初始动作集一致？ | 机制触发位置 | H2相对价值/排序变化 | H4（若运行） | 证据等级 |
|---|---|---|---|---|---|---|---|

然后回答：

1. 原12题是共同价值平移、小幅相对变化，还是出现分支/缓存/评分错误？
2. H=2到底计什么？后续商店是否真正花钱？reward如何记录后果？
3. 新规则实际尝试几组、哪些完整通过、失败/partial原因是什么？
4. 是否存在同一初始动作集合内、能够执行验证的相对价值变化？没有也如实说没有。
5. 若只在H4出现变化，是哪个实际事件及哪条价值路径导致的？
6. 下一步更有依据的是：冻结新变换并在新seed复制；修reference/continuation；修工程接线；还是暂缓money敏感性分支、先保留普通/稳定题研究？

多个原因可并存，不强行给出唯一根因。使用分项状态：

- `REFERENCE_PATH_EXPLAINED / UNRESOLVED / IMPLEMENTATION_ISSUE`
- `MONEY_VALUE_RESPONSE_OBSERVED / NOT_OBSERVED / INCOMPLETE`
- `HORIZON_SENSITIVITY_OBSERVED / NOT_OBSERVED / NOT_TESTED`

“观察到相对变化”不等于有测量效度；“12题不翻转”不等于 C 方向失败。旧题保留为普通/稳定关系的开发候选，不改称已验证模型不变性。

新规则经过这三个开发parent后，即使成功，也必须先冻结再到新seed独立验证；不能把围绕这些开发数据设计出的规则说成已在未见样本上泛化。

最后明确：本轮没有新增模型表现，C-PRED/C-INC仍未验证。停止重复证明环境能跑；本轮应交付机制证据或一个具体可证伪的下一步，而不是仅重复 `NOT_READY`。
