# BalatroCF

> **When Do Short Evaluations Misrank Long-Horizon Agents?**
> Contrast-Aware Evaluation under Budget Constraints（研究候选方向）

本项目研究预算有限时，如何可靠比较长程 Agent 的长期任务表现。
当前关注两个问题：短期测验是否会系统性误判长期性能；能否利用两个 Agent 在共同任务上的中间轨迹，决定哪些路径值得继续执行，从而以更低成本获得可靠的长期性能差异估计。

项目源于 engine-grounded counterfactual probe discovery（原 `EGCPD-1.1`，已归档）。历史 R0/R1 未观察到等响应预算下高 Gamma 反事实题的预测增量；Stage A–A.6 已建立受限动作协议下的真实游戏状态采集、恢复、分支和成本记录能力。现转向科学假设验证，而不是继续扩大题库或重复环境工程。

**状态：Stage A.6 完成；Stage B0-R 待用户明确授权 / 待核验本地最新结果。**
目前尚未获得新方向的独立确认、理论分离或真实 LLM 评测增益；**ICML 2027 是有条件投稿目标**（内部 Go/No-Go 节点为 2026-12-21）。

> **仓库范围说明**：本公开仓库仅包含轻量核心代码、科学方案、进度、文献矩阵与里程碑报告/汇总表；约 2.14 GB 的原始轨迹日志（`.jsonl`/`.log`）、存档检查点（`.jkr`）、文献 PDF 与历史 JSON manifest 保存在完整离线交接包中，详见 [REPRODUCIBILITY.md](REPRODUCIBILITY.md) 与 [包内清理与复现说明.md](包内清理与复现说明.md)。

---

## 1. 快速导航与当前权威入口（2026-12-11）

| 阅读目的 | 当前状态 | 入口 |
|---|---|---|
| 新总体科学方案 | `CAEV-0.1`，待验证（`EGCPD-1.1` 已归档） | [EXPERIMENT_PLAN.md](BalatroCF/EXPERIMENT_PLAN.md) |
| 当前唯一执行入口 | A.6 已完成；`WAITING_FOR_AUTHORIZATION`，授权后切换 B0-R | [CODEX_NEXT_RUN.md](BalatroCF/CODEX_NEXT_RUN.md) |
| 科学与工程证据 | 工程基础完成；排序失配、效率、可靠性待检验（G1–G5） | [PROJECT_PROGRESS.md](BalatroCF/PROJECT_PROGRESS.md) |
| 下一轮科学实验 | Stage B0-R：精确模拟器＋配对差异＋最强基线（拟议待授权） | [B0-R 实验计划](BalatroCF/试验方案/B0R_CONTRAST_EVALUATION.md) |
| 最近邻工作与创新风险 | ACES、EarlyEval、RIDO、Multi-Fidelity BAI、STEP、PP-LUCB、MF-ABC 等 | [文献矩阵](BalatroCF/notes/contrast_eval_related_work.md) · [红队审查](BalatroCF/PLAN_CRITIQUE.md) |
| 历史 Balatro 冻结协议 | `BCF-A5-EVAL-v1.0`，受限动作范围（只读） | [evaluation_protocol_v1.md](BalatroCF/outputs/run_20261129_stage_a5_close_01/evaluation_protocol_v1.md) |
| 交接、复现与治理 | 公开轻量快照 / 完整离线包分级说明与工作区规则 | [工作文档.md](工作文档.md) · [REPRODUCIBILITY.md](REPRODUCIBILITY.md) · [AGENTS.md](BalatroCF/AGENTS.md) |

---

## 2. 已有阶段性实验结果与证据边界（历史资产与动机）

> 以下结果均来自前期真实引擎或精确模拟器实验，原始数据保持只读。它们分别构成**工程验证资产**与**新研究问题的实证动机**，**尚未证明**新方向的排序反转、配对收益、理论分离或真实 LLM 长期预测效度。

### ① Pilot-01：冻结反事实题与本地模型诊断
- **内容**：建立真实商店状态的 base / causal / control 成对题集，主集冻结为 **12 个 money-threshold Joker pairs**。
- **核心发现**：
  - Ordinary 单点基线触顶（多系统 regret 为 0）；固定 20 Seed 的 Full-game 胜率触底（`0/20` 胜，floor-censored）；
  - Balatro-CF 主集测出窄机制局部诊断梯度：Qwen3-4B（regret `0.0000` / causal flip `1.0000` / Reliability@3 `1.0000`）vs Qwen2.5-7B（regret `0.0556` / causal flip `0.8333` / Reliability@3 `0.9444`）。
- **结论边界**：`CF_SIGNAL_WITH_CEILING`——仅窄局部诊断信号，不可宣称已测得长期 LLM 能力或一般因果推理能力。
- **主要报告**：[CF_VS_BASELINE_REPORT.md](BalatroCF/benchmark/outputs/pilot_01/CF_VS_BASELINE_REPORT.md) · [MODEL_GRADIENT_REPORT.md](BalatroCF/benchmark/outputs/pilot_01/MODEL_GRADIENT_REPORT.md) · [PILOT_01_REPORT.md](BalatroCF/benchmark/outputs/pilot_01/PILOT_01_REPORT.md)

### ② probe_9_28（D7）：可解释经济约束决策探针
- **内容**：12 个独立 Seed、Ante 2–4 的真实 parent 上构造 12 组 low/high 资金配对（`money_voucher_plus_joker_v1`），固定 `buy voucher` 前缀后验证后续最便宜 Joker 的可执行性反转。
- **核心发现与边界**：12/12 通过引擎级连续购买验证；仅证机制可执行，不代表长期预测效度。
- **主要报告**：[D7_REPORT.md](BalatroCF/outputs/c_pilot_01/probe_9_28/D7_REPORT.md)

### ③ R0 / R1：三阶段采购模拟器中的反事实增量检查（关键负结果）
- **内容**：在可精确求解的三阶段采购**模拟环境**（无 Live Balatro、无 LLM）中，比较普通题（`O-RAND` / `O-CRS`）与反事实配对题（`CF-RAND` / `CF-GAMMA` / `CF-OCC` / `CF-CRS` 及关系特征 `REL`）在 12 / 24 状态响应预算下的完整任务回报预测 MAE。
- **核心发现（`R1_NO_CF_INCREMENT`）**：
  - 高 Gamma 强对比候选非常稀少（R0 仅 5/960，R1 仅 11/960）；等状态响应预算下，配对题覆盖的独立 parent 减半（6/12 vs 12/24）；
  - R1 ALL 条件下（MAE 越低越好）：12-call `O-RAND = 0.014902` vs `CF-GAMMA-MEAN = 0.026650` vs `CF-GAMMA-REL = 0.045873`；24-call 对应 `0.012834`、`0.017316`、`0.046587`；
  - 题池压缩误差（~0.002–0.006）与完整任务回报预测误差（~0.011–0.019）明显分离；R0 候选顺序受 Python `set` 迭代顺序影响的复现限制已记录（原数据未改写）。
- **结论边界**：此负结果是转向新方向的动机，**不可外推为“所有反事实测验无效”**，也不代表已发现真实 LLM 排序反转或已证明路径条件继续有效。
- **主要报告与汇总表**：[R0_REPORT.md](BalatroCF/outputs/egcpd/r0/run_20261009_r0_v3/R0_REPORT.md)（[method_summary.csv](BalatroCF/outputs/egcpd/r0/run_20261009_r0_v3/confirm/method_summary.csv)）· [R1_REPORT.md](BalatroCF/outputs/egcpd/r1/run_20261009_r1_mechanism_sensitivity_v3/R1_REPORT.md)（[method_summary.csv](BalatroCF/outputs/egcpd/r1/run_20261009_r1_mechanism_sensitivity_v3/confirm/method_summary.csv) · [paired_differences.csv](BalatroCF/outputs/egcpd/r1/run_20261009_r1_mechanism_sensitivity_v3/confirm/paired_differences.csv)）

### ④ Stage A / A.5：真实引擎采集汇总与受限局部协议冻结
- **内容**：汇总前期多策略采集覆盖与成本，冻结受限动作协议 `BCF-A5-EVAL-v1.0`（Balatro 11.5 r1 + BalatroBot 1.5.1，去 Seed/RNG/隐藏牌序/运行时卡 ID）。
- **核心发现与边界**：形成 3 条受限认证 probe 记录、12 条 PARTIAL 候选，并验证 1/2/4 步短续跑工程可行（5/5 后继哈希一致）；**不代表认证完整动作空间、不代表所有 checkpoint 均严格 raw-hash 等价，也不代表长期回放充分验证**。
- **主要报告**：[stage_a_consolidated_report.md](BalatroCF/outputs/stage_a_consolidated_report.md) · [stage_a5_live_final_report.md](BalatroCF/outputs/run_20261129_stage_a5_live_01/reports/stage_a5_live_final_report.md) · [stage_a5_close_report.md](BalatroCF/outputs/run_20261129_stage_a5_close_01/stage_a5_close_report.md) · [evaluation_protocol_v1.md](BalatroCF/outputs/run_20261129_stage_a5_close_01/evaluation_protocol_v1.md)

### ⑤ Stage A.6（最新真实引擎工程运行）：状态采集成本与覆盖 Pilot
- **内容**：2 个历史工程 Seed（`SFQC9MERQW8`、`SFQUJBM6KCS`）× 3 种规则策略（`G0 / G1 / G2`，无 LLM）共 6 条轨迹；5 局自然败局，1 条 G2 轨迹在 80 步上限处**预算截断**（最高 Ante 3）。
- **核心数字（严格区分统计分母）**：
  - 共 **167 条状态记录**（**117 条有效决策记录**、45 强制过渡、5 终局），对应 **113 个唯一有效决策语义状态** 与 **159 个唯一完整语义状态/观察**；
  - **18/18 次恢复检查通过**，对应 **10 个唯一候选根**；5/6 备选分支执行并改变状态；新增 **4 条受限范围 QUALIFIED probe**（与 A.5 既有 3 条独立保存）；
  - 成本（限定口径）：总计 **539.792 s**、**372 次 RPC**、0 次 RPC 错误；`C_capture = 4.029 s` / 唯一有效决策状态（仅含轨迹时间）；`C_restore = 1.059 s` / `load` RPC（不含后验核验，非网络延迟）；`C_qualification = 134.948 s` / 新增 probe（全轮均值，非边际成本）。
- **结论边界**：不可解读为 113 个独立统计样本、18 个独立恢复根或 7 个跨批次去重独立认证题；仅支持工程可行性，不支持新策略长期泛化效度。报告顶部为最终完成结论，文末保留的历史阻塞记录仅作过程审计。
- **主要报告与表格**：[stage_a6_final_report.md](BalatroCF/outputs/run_20261201_stage_a6_01/stage_a6_final_report.md) · [stage_a6_policy_comparison.md](BalatroCF/outputs/run_20261201_stage_a6_01/stage_a6_policy_comparison.md) · [stage_a6_state_coverage.csv](BalatroCF/outputs/run_20261201_stage_a6_01/stage_a6_state_coverage.csv) · [stage_a6_cost_breakdown.csv](BalatroCF/outputs/run_20261201_stage_a6_01/stage_a6_cost_breakdown.csv)

---

## 3. 当前待讨论的科学问题（按优先级）

1. **短期—长期排序失配是否真实存在？** 预先定义长期任务分布、终局效标、短期代理及近似平局阈值；区分结构性反转、采样噪声和历史预测器迁移失败。R0/R1 负结果是动机，不是新现象的证明。
2. **配对轨迹差异是否有独立增量价值？** 相同任务下直接估计两个 Agent 的终局差异，是否比独立能力估计更省成本？共同随机数本身不是新贡献；配对收益需要实测。
3. **多阶段路径继续是否优于最强两级审计？** 必须与经过优化的 pairwise two-stage audit、固定长度随机截断、ACES 的配对适配及完整配对 MC 公平比较；若两级方法已达到相同效果，不继续堆叠复杂算法。
4. **可靠性怎样保证？** 继续概率严格为正、记录完整，预测和筛选不读未观察标签；区分无偏性、有限样本置信区间和实际错判率；允许证据不足。将能力差距而非预测器置信度作为比较目标。
5. **外部效度与投稿门槛。** R0/R1 是三阶段规则策略模拟；真实 LLM 证据优先使用合法可访问的带终局标签公共轨迹。历史 Balatro Seed 仅供开发，真实 live 开销需单独授权。**2026-12-21** 按科学发现、最强基线和创新性作内部 Go/No-Go。

---

## 4. 仓库目录结构与历史标注

```text
.
├── README.md                                  # 本文件：项目总览与阅读导航
├── REPRODUCIBILITY.md                         # 三级复现说明（公开快照 / 离线包 / 新 B0-R）与投稿治理
├── 工作文档.md                                 # 跨设备工作与交接总览
├── 包内清理与复现说明.md                        # 完整离线包与公开快照边界说明
└── BalatroCF/
    ├── EXPERIMENT_PLAN.md                     # 【当前】总体科学方案 CAEV-0.1（PROPOSED）
    ├── CODEX_NEXT_RUN.md                      # 【当前】唯一执行入口（WAITING_FOR_AUTHORIZATION）
    ├── PROJECT_PROGRESS.md                    # 【当前】工程基线与 CAEV-0.1 科学验收矩阵
    ├── AGENTS.md                              # 【当前】工作区与实验治理规则
    ├── PLAN_CRITIQUE.md                       # 【当前】CAEV-0.1 / B0-R 红队批判审查
    ├── CHANGELOG.md                           # 完整演进日志（顶部已同步至 2026-12-11）
    ├── 试验方案/
    │   ├── B0R_CONTRAST_EVALUATION.md         # 【拟议待授权】Stage B0-R 执行协议
    │   └── 验证阶段试验方案.md                  # [HISTORICAL / SUPERSEDED] 早期 Seed-to-State 方案
    ├── notes/
    │   ├── contrast_eval_related_work.md      # 【当前】CAEV-0.1 最近邻文献与创新风险矩阵
    │   ├── 06_game_based_agent_evaluation_reading.md
    │   └── archive/                           # 历史归档（EGCPD-1.1、A.6 入口、旧红队与旧规划原文）
    ├── 文献/文献概述.md                        # [HISTORICAL] 9–10 月游戏/因果文献笔记（PDF 在离线包）
    ├── configs/                               # 只读冻结配置（protocol_lock.json 等）
    ├── benchmark/                             # Python 工程代码包（balatro-cf >= Python 3.11）
    │   ├── pyproject.toml                     # 历史依赖定义（无外部运行时依赖）
    │   ├── requirements-b0r.txt               # B0-R 模拟器分析独立参考依赖（numpy/scipy/pytest）
    │   ├── src/balatro_cf/                    # 核心源码
    │   ├── tests/                             # 离线单元测试
    │   └── outputs/pilot_01/                  # [READ-ONLY] Pilot-01 报告与图表
    ├── outputs/                               # [READ-ONLY] 里程碑报告、汇总 CSV 与 R0/R1 模拟器代码
    └── [HISTORICAL / SUPERSEDED 根目录旧文档]   # NEXT_PHASE_PLAN.md, Ideas.txt, 实验策略.md,
                                               # CODEX_NEXT_RUN_R1.md, D3/D4/D5, Research_Brief_2026-10-16.html
```

---

## 5. 离线代码与复现入口

详细三级复现说明（公开轻量快照 vs 完整离线交接包 vs 新 Stage B0-R）见 [REPRODUCIBILITY.md](REPRODUCIBILITY.md)。基础代码包离线自检（Python `>=3.11`，无需 Balatro 本体或 API Key）：

```bash
cd BalatroCF/benchmark
python -m pip install -e ".[test]"
python -m pytest -q
balatro-cf validate-dataset
```
