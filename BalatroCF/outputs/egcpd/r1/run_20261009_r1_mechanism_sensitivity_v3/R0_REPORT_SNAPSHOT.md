## Material Passport

- ID: `R0-20261009-v3`
- Type: exact finite-environment experiment result
- Status: `COMPLETE`
- Scope: 5 development batches + 20 confirmation batches; no LLM/API/Balatro calls
- Primary artifacts: `confirm/method_summary.csv`, `confirm/paired_method_differences.csv`, `confirm/compression_summary.csv`

## 先回答四个问题

在这个三阶段采购环境中，只按差异大小挑题没有显示预测优势。12 个状态响应预算下，按差异挑选的配对题平均误差为 0.0194，高于随机配对题 0.0166，也高于普通随机题 0.0128；24 个响应时仍没有胜出。加入训练规则的访问范围和行为校准没有形成稳定收益：配对校准相对普通校准在 12 个响应时几乎相同，在 24 个响应时更差。配对校准与普通校准的差值分别为 +0.0001 和 +0.0026，方向不一致且逐批波动。题池平均分的压缩误差约 0.002–0.006，但预测完整任务回报的误差约 0.011–0.019，二者明显分离。当前证据支持“普通小题集可以提供有限预测信号”，不支持“差异越大越能预测”，也不支持配对题在本设置中带来额外收益。

结论：`COMPACT_PREDICTION_WITHOUT_CF_INCREMENT`

## 方法比较

MAE 越低越好；区间为按批次重采样的探索性区间。

| 方法 | 12响应 MAE | 24响应 MAE | 解释 |
|---|---:|---:|---|
| O-RAND | 0.01277 | 0.01085 | 普通随机题，两个预算均最好 |
| O-CRS | 0.01871 | 0.01375 | 普通题加训练策略校准 |
| CF-RAND | 0.01663 | 0.01217 | 配对题随机选择 |
| CF-GAMMA | 0.01938 | 0.01354 | 只按差异大小选择 |
| CF-OCC | 0.01884 | 0.01311 | 差异大小乘训练策略访问权重 |
| CF-CRS | 0.01882 | 0.01631 | 配对题加训练策略校准 |
| TRAIN-MEAN | 0.03978 | 0.03978 | 不看题目的零题基线 |

## 预先指定的配对比较

`delta_MAE = 方法 − 基线`，负值代表方法更好。

| 比较 | 12响应差值 | 24响应差值 | 12响应逐批胜/平/负 | 24响应逐批胜/平/负 |
|---|---:|---:|---:|---:|
| CF-CRS − O-CRS | +0.00011 | +0.00256 | 9/0/11 | 4/0/16 |
| CF-GAMMA − CF-RAND | +0.00274 | +0.00137 | 7/0/13 | 7/0/13 |
| CF-OCC − CF-GAMMA | −0.00053 | −0.00044 | 5/13/2 | 2/16/2 |
| CF-CRS − CF-GAMMA | −0.00056 | +0.00277 | 8/0/12 | 5/0/15 |

这些区间跨过零或在两个预算间改变方向，不能说存在稳定增益。

## 压缩分数与完整任务回报

| 方法 | 预算 | 题池平均分压缩误差 | 完整任务回报预测误差 |
|---|---:|---:|---:|
| O-RAND | 12 | 0.00360 | 0.01277 |
| O-RAND | 24 | 0.00205 | 0.01085 |
| O-CRS | 12 | 0.00462 | 0.01871 |
| O-CRS | 24 | 0.00334 | 0.01375 |
| CF-GAMMA | 12 | 0.00645 | 0.01938 |
| CF-GAMMA | 24 | 0.00360 | 0.01354 |
| CF-CRS | 12 | 0.00559 | 0.01882 |
| CF-CRS | 24 | 0.00423 | 0.01631 |

题目能否复现候选池平均分，不能直接代表能否预测完整任务回报；本轮清楚观察到这一分离。

## 数据规模与成本

- 每个确认批次 48 个不同 parent，共 960 个确认 parent；每批保留全部候选尝试和拒绝原因。
- 5 个保守规则组、18 个规则策略；每个批次完整留出一个组，20 个批次共 100 个留出折。
- 12 响应预算：普通题 12 个状态，配对题 6 组×2 状态。
- 24 响应预算：普通题 24 个状态，配对题 12 组×2 状态。
- 20 批次耗时约 28 秒；精确动作价值查询 53,097 次，策略状态响应 155,089 次，规划内部转移 376,316 次。
- 模型调用、API 费用、新 Balatro 执行均为 0。

## 完整性与边界

- 4 个 R0 单元测试通过；其中包含旧两阶段手算例、动态规划与路径枚举一致性、策略回报恒等式、共同动作集合和面板预算检查。
- 预测文件先落盘，再解封完整任务回报；确认文件中未发现 `Y`、`actual` 或 fixture 标记泄漏。
- 训练选择器未读取留出组；配对题的两状态均计入逻辑预算。
- 本实验是规则策略的精确桥接实验，不是 LLM 泛化结果，也不是 Balatro 结果。没有验证 R0 是否能降低真实引擎查询成本；没有运行 C-PRED/C-INC 的 LLM 或整局版本。

## 下一步

先把 R0 的负结果固定为方法边界：差异大小本身不足以保证长期预测，配对结构也没有自动带来增益。下一步应优先检查策略访问分布与候选机制之间的错配，并在不改变主结论的前提下做一次预注册的任务分布敏感性分析；若要回到 Balatro，先修复能完成盲注结算的后续策略，再只验证少量真实机制，暂不扩大模型评测。

## Artifacts

- [r0_protocol_lock.json](r0_protocol_lock.json)
- [RUN_MANIFEST.json](RUN_MANIFEST.json)
- [method_summary.csv](confirm/method_summary.csv)
- [paired_method_differences.csv](confirm/paired_method_differences.csv)
- [compression_summary.csv](confirm/compression_summary.csv)
- [no_leakage_checks.json](confirm/no_leakage_checks.json)
- [candidate_relations.jsonl](confirm/candidate_relations.jsonl)
- [selected_panels.jsonl](confirm/selected_panels.jsonl)
- [predictions_before_labels.jsonl](confirm/predictions_before_labels.jsonl)
- [prediction_results.csv](confirm/prediction_results.csv)
