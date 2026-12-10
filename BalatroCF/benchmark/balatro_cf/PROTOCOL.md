# Balatro-CF 预注册式实验协议

## Material Passport

- Artifact ID: `BCF-PROTOCOL-001`
- Type: code experiment plan
- Status: READY_FOR_PILOT
- Verification status: ANALYZED；真实游戏与模型实验尚未执行
- Date: 2026-09-01
- Owners: 研究者 A（环境与评测器）、研究者 B（数据与统计）

## 问题与假设

研究对象是商店阶段的单步决策，不是完整对局排行榜。模型看到原始游戏状态和枚举后的合法动作，只能返回一项动作及其参数。

RQ1 问关键状态改变后，Agent 会不会换到 rollout reference 支持的动作。H1：能力较强的 Agent 在 causal pair 上取得更高的 causal flip accuracy 和更低 regret。

RQ2 检查模型是否会被 JSON 字段顺序、合法动作展示顺序等表示变化带偏。H2：同一游戏状态的 base/control 决策应相同；invariance error 越低越好。

RQ3 检查局部指标是否能预测完整对局进度。H3：按 agent 和 seed 汇总后，`1 - normalized regret` 与完整对局进度呈正相关。该分析只报告关联，不能解释成因果效应。

## 实验单位与采样

先从 40 个 seed 采集约 160 个候选商店状态，覆盖 Ante 2–6。开发集使用 10 个 seed，保留约 25 个 base 状态；测试集使用其余 30 个 seed，保留约 75 个。拆分发生在 seed 层，任何由同一 seed 生成的状态都不能跨集合。

每个 base 状态只配一个 causal intervention，并另建一个 control。计划保留 100 个 triplet，也就是 300 个决策项。候选被淘汰不算模型失败；淘汰原因写入 manifest，至少区分存档失败、动作集合错误、reference CI 重叠、干预未改变参考动作和人工争议。

人工夹具不计入这 300 项。

## 状态干预

允许四类因果变化：money 跨越购买阈值、Joker 槽位压力、rental/perishable/edition 属性、影响下两场 Blind 的 hands/discards。每次只改变一个预先登记的机制变量；若为了实现槽位变化而增删 Joker，需补偿金钱，并把所有执行步骤写入 `intervention_delta`。

control 只改变序列化或表述，不能重排 Joker、手牌或其他有游戏效果的列表。生成后比较 canonical state hash；base 与 control 必须一致。

## Rollout reference

每个合法商店动作都从同一个 `.jkr` 检查点恢复，再执行该动作。冻结的后续策略运行到两场 Blind 结束，20 次 continuation 使用相同的 policy seed 序列。价值函数固定为：

```text
V(a) = 0.70 × clear_two_blinds
     + 0.20 × clipped_terminal_chip_ratio
     + 0.10 × normalized_economy
```

`normalized_economy` 使用 `clip(max(money, 0) / 25, 0, 1)`。仓库里的 `FrozenRandomHandPolicy` 只适合接线测试，因为它随机选择最多五张牌，也不买后续商店物品；正式采集前，研究者 A 应冻结一套更强的规则策略，但不能在查看测试模型结果后继续修改。

主测试集要求最佳动作的 bootstrap 95% CI 下界高于次优动作上界，而且 causal intervention 改变参考最佳动作。没通过门槛的状态进入 exploratory split；论文不能把它们混入主指标。

## Agent 与运行控制

正式配置包含 `gpt-5`、`gpt-5-mini`、Qwen3-8B-Instruct 4-bit 和 Qwen3-14B-Instruct 4-bit；如果 API 退役，只能替换为供应商标明的直接后继模型，并在实验记录中保留原计划、替换理由与精确 ID。另跑 random legal、greedy economy 和 rollout reference。

四个模型使用同一 system prompt、原始状态、动作 schema、temperature 设定和最大输出长度。每项运行 3 次。失败不自动重试；网络或服务故障标为 infrastructure error，修复后按预先写明的补跑规则处理，不能只补失败模型的低分案例。

公开报告不得包含密钥、模型隐藏推理或受版权限制的游戏存档。

## 指标与统计

主指标：

```text
normalized regret = (Vbest - Vchosen) / (Vbest - Vworst)
```

非法、缺失或解析失败动作记为 regret 1。若全部动作的 reference value 相同，合法动作 regret 为 0，但该状态因 reference 模糊不能进入主集。

Causal flip 要求同一 repeat 的 base 和 causal 都达到 regret ≤ 0.1，并且动作发生变化。Invariance error 统计 base/control 动作不同的比例；任一侧非法也算 error。Reliability@3 要求同一项三次都达到 regret ≤ 0.1。

报告每个模型的均值、按 seed 聚类的 bootstrap 95% CI、干预类别分组、tokens、延迟和费用。比例差异使用配对 seed bootstrap；多模型成对比较使用 Holm 校正。样本只有 30 个测试 seed，因此重点报告效应量与区间，不把 `p < .05` 当作唯一结论。

RQ3 使用 15 个预先抽取的测试 seed。完整对局进度记作 `(ante_num - 1) × 3 + round_num`；`predictive-validity` 命令按 agent、seed 配对并输出 Spearman ρ。若配对数不足 12，只列散点和描述统计，不做相关性主张。

## 两人安排

| 周 | 研究者 A | 研究者 B | 冻结点 |
|---|---|---|---|
| 1 | 安装 BalatroBot，跑 health 和 20 次 fidelity | 建 manifest、复核相关工作 | 版本清单 |
| 2 | 完成状态采集与 action 枚举 | 写标注规则，完成 10 项训练 | schema v1 |
| 3 | 收集候选检查点 | 初审可解释性、记录淘汰原因 | 候选集 |
| 4 | 冻结后续策略并计算 reference | 复核高 regret 或异常轨迹 | evaluator v1 |
| 5 | 生成 causal/control | 双人标注 20 对，算 κ | dataset v1 |
| 6 | 跑三个离线基线与适配器测试 | 冻结统计脚本、表格模板 | code/data freeze |
| 7 | 运行四个模型 | 审计日志与成本 | decision results |
| 8 | 跑完整对局 | 错误分类与相关性分析 | RQ1–RQ3 |
| 9 | 写方法和系统 | 写结果与限制 | workshop draft |
| 10 | 消融、复跑固定子集 | 数字审计和匿名材料 | submission bundle |

任何一方改动 prompt、reference policy、数据筛选或主指标，都要更新 protocol changelog；看过测试结果后再改方法属于探索性分析，必须单独标注。

## 停止条件

- 20 次 save/load 有一次 canonical hash 不一致：停止采集。
- 真实状态中无法可靠枚举合法动作：先修 action extractor，不能让模型自行猜动作集合。
- 最终少于 60 个合格 base 状态或少于 20 个测试 seed：将论文定位改为 pilot，不报告模型排名。
- 双人标注 Cohen’s κ < 0.70：修订规则，重新训练并重标 20 对。
- rollout reference 在人工复核中一致率低于 80%：暂停模型实验，先处理 evaluator validity。

## 交付文件

匿名仓库包含代码、case JSON、seed、版本锁定、prompt、run JSONL、统计输出和淘汰 manifest。`.jkr`、Balatro 可执行文件及游戏资源不公开；README 写清正版游戏要求。
