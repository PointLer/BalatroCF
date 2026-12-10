# BalatroCF

> **BalatroCF / Engine-Grounded Counterfactual Probe Discovery for Compact Agent Evaluation**  
> BalatroCF 项目，计划投递 ICML 2027。

本仓库整理了项目的**科学方案、交接说明、当前进度、核心实验报告、关键汇总表与基准评测代码**，供团队成员快速了解研究全貌、结论边界并讨论下一步方向。

> **说明**：为保持仓库轻量易读，本仓库**不包含**约 2.14 GB 的原始轨迹/日志（`.jsonl` / `.log`）、游戏存档检查点（`.jkr`）、文献 PDF 及凭据文件；完整离线归档及 8,905 条 SHA-256 校验记录保存在项目交接包中（见 [包内清理与复现说明.md](包内清理与复现说明.md)）。

---

## 1. 一分钟了解当前进度（截至 2026-12-10）

| 项目维度 | 当前状态 | 入口文档 |
|---|---|---|
| **总体研究方案** | `EGCPD-1.1`（方法设计与分层验证框架，非全部阶段自动授权） | [EXPERIMENT_PLAN.md](BalatroCF/EXPERIMENT_PLAN.md) |
| **当前执行节点** | **Stage A.6 已完成**；**Stage B 仅有离线协议草案**，等待讨论修订与授权 | [CODEX_NEXT_RUN.md](BalatroCF/CODEX_NEXT_RUN.md) |
| **综合交接文档** | 跨设备交接总览：目标、各阶段发现、结论边界与复现步骤 | [工作文档.md](工作文档.md) |
| **最新进度记录** | Stage A.6 完整工程指标、成本与 A.5 冻结基线汇总 | [PROJECT_PROGRESS.md](BalatroCF/PROJECT_PROGRESS.md) |
| **冻结局部协议** | `BCF-A5-EVAL-v1.0`（受限动作空间与恢复审计协议） | [evaluation_protocol_v1.md](BalatroCF/outputs/run_20261129_stage_a5_close_01/evaluation_protocol_v1.md) |
| **下一阶段草案** | Stage B（1/2/4 步局部测验 vs 长期效标）离线草案，尚未冻结 | [stage_b_proposed_protocol.md](BalatroCF/outputs/run_20261201_stage_a6_01/stage_b_proposed_protocol.md) |
| **工作区与实验纪律** | 只读历史证据、分 run 留痕、边界诚实报告规范 | [AGENTS.md](BalatroCF/AGENTS.md) |

### 核心研究问题

我们研究**预算受限的高效 Agent 评测（Sample-Efficient / Active Agent Evaluation）**：
1. **候选发现与认证（`C-DISC` / `C-CERT`）**：能否从真实可执行的游戏机制中，以较低引擎查询成本发现并认证有真实决策权衡、可恢复、可重复的局部测试探针？
2. **外部预测效度（`C-PRED`）**：少量紧凑局部测验（单点、反事实配对或 1/2/4 步短续跑）能否在**独立 Seed 与未见 Agent 家族**上预测长期游戏表现？
3. **方法增量（`C-INC`）**：在相同评测预算下，反事实干预/主动发现相对普通随机题或随机干预是否带来额外预测收益？

> **关键边界**：截至目前，项目完成了若干真实引擎采集/恢复工程验证、局部诊断实验以及无 LLM 模拟器研究；**尚未完成独立样本上的长期预测效度验证（`C-PRED` / `C-INC` 均未证实）**。

---

## 2. 已有阶段性实验结果总览

### ① Pilot-01：冻结反事实题与本地模型诊断
- **内容**：建立真实商店状态的 base / causal / control 成对题集，主集冻结为 **12 个 money-threshold Joker pairs**。
- **核心发现**：
  - Ordinary 单点基线触顶（多系统 regret 均为 0，无法区分）；
  - 固定 20 Seed 的 Full-game 主指标（是否获胜）触底（所有已测系统均为 0/20 胜，floor-censored）；
  - Balatro-CF 主集测出了成对响应梯度：Qwen3-4B（regret `0.0000` / causal flip `1.0000` / Reliability@3 `1.0000`）vs Qwen2.5-7B（regret `0.0556` / causal flip `0.8333` / Reliability@3 `0.9444`）。
- **结论判定**：`CF_SIGNAL_WITH_CEILING`——有局部诊断信号，但主集机制单一、强模型接近天花板，不能外推为跨机制或长期预测效度。
- **主要报告**：
  - [CF_VS_BASELINE_REPORT.md](BalatroCF/benchmark/outputs/pilot_01/CF_VS_BASELINE_REPORT.md)
  - [MODEL_GRADIENT_REPORT.md](BalatroCF/benchmark/outputs/pilot_01/MODEL_GRADIENT_REPORT.md)
  - [PILOT_01_REPORT.md](BalatroCF/benchmark/outputs/pilot_01/PILOT_01_REPORT.md)

### ② probe_9_28：可解释经济约束决策探针
- **内容**：在 12 个独立 Seed、Ante 2–4 的真实 parent 上构造 12 组 low/high 资金配对（规则 `money_voucher_plus_joker_v1`），固定 `buy voucher` 前缀后，low 无法继续购买最便宜 Joker、high 可以继续购买。
- **核心发现**：12/12 题组通过引擎级连续购买验证；证明了机制明确、可执行的经济约束探针，但未测试 LLM，也不等于通用策略最优性。
- **主要报告**：[D7_REPORT.md](BalatroCF/outputs/c_pilot_01/probe_9_28/D7_REPORT.md)

### ③ R0 / R1：三阶段采购模拟器中的紧凑预测与反事实增量检查（重要负结果）
- **内容**：在可精确求解的三阶段采购**模拟环境**（无 Live Balatro、无 LLM）中，比较普通题（`O-RAND` / `O-CRS`）与反事实配对题（`CF-RAND` / `CF-GAMMA` / `CF-OCC` / `CF-CRS` 及关系特征 `REL`）在 12 / 24 状态响应预算下对未见规则策略完整任务回报的预测 MAE。
- **核心发现（`R1_NO_CF_INCREMENT`）**：
  - R0/R1 各自 960 个确认 parent 中，高 Gamma 强对比候选非常稀疏（R0 仅 5/960，R1 仅 11/960）；
  - 相同状态响应预算下，配对题覆盖的独立 parent 数量只有普通单点题的一半（6/12 vs 12/24）；
  - R1 ALL 条件下（MAE 越低越好）：
    - 12-call：`O-RAND = 0.014902` vs `CF-GAMMA-MEAN = 0.026650` vs `CF-GAMMA-REL = 0.045873`；
    - 24-call：`O-RAND = 0.012834` vs `CF-GAMMA-MEAN = 0.017316` vs `CF-GAMMA-REL = 0.046587`；
  - 题池平均分的压缩误差（~0.002–0.006）与完整任务回报预测误差（~0.011–0.019）明显分离；
  - 审计同时记录了 R0 候选顺序受 Python `set` 迭代顺序影响的复现限制（原始结果未篡改）。
- **意义**：诚实保留负结论——在该模拟器、分布和等预算设定下，未观察到反事实配对相对普通随机题的额外预测收益；提示必须重新审视候选覆盖、预算公平性与短多步探针设计（不得直接外推为“Balatro/LLM 上反事实无用”）。
- **主要报告与汇总表**：
  - [R0_REPORT.md](BalatroCF/outputs/egcpd/r0/run_20261009_r0_v3/R0_REPORT.md)（汇总：[method_summary.csv](BalatroCF/outputs/egcpd/r0/run_20261009_r0_v3/confirm/method_summary.csv)）
  - [R1_REPORT.md](BalatroCF/outputs/egcpd/r1/run_20261009_r1_mechanism_sensitivity_v3/R1_REPORT.md)（汇总：[method_summary.csv](BalatroCF/outputs/egcpd/r1/run_20261009_r1_mechanism_sensitivity_v3/confirm/method_summary.csv)、[paired_differences.csv](BalatroCF/outputs/egcpd/r1/run_20261009_r1_mechanism_sensitivity_v3/confirm/paired_differences.csv)）

### ④ Stage A / A.5：真实引擎采集汇总与受限局部评测协议冻结
- **内容**：合并分析前期多策略采集覆盖与成本，并冻结受限动作协议 `BCF-A5-EVAL-v1.0`（Balatro 11.5 r1 + BalatroBot 1.5.1，移除 Seed/RNG/隐藏牌序/运行时卡 ID 的公开 Observation，严格区分 `DECISION` 与 `FORCED_TRANSITION`）。
- **核心发现**：验证了明确受限范围内的商店/卡包/手牌出牌与弃牌分支、恢复一致性与 1/2/4 步短续跑（5/5 后继哈希一致），形成 3 个受限 QUALIFIED probe 与 12 个 PARTIAL 候选；**不代表认证了完整 Balatro 动作空间**。
- **主要报告**：
  - [stage_a_consolidated_report.md](BalatroCF/outputs/stage_a_consolidated_report.md) / [stage_a_recommendation.md](BalatroCF/outputs/stage_a_recommendation.md)
  - [stage_a5_live_final_report.md](BalatroCF/outputs/run_20261129_stage_a5_live_01/reports/stage_a5_live_final_report.md)
  - [stage_a5_close_report.md](BalatroCF/outputs/run_20261129_stage_a5_close_01/stage_a5_close_report.md)
  - [evaluation_protocol_v1.md](BalatroCF/outputs/run_20261129_stage_a5_close_01/evaluation_protocol_v1.md)

### ⑤ Stage A.6（最新真实引擎运行）：状态采集成本与覆盖 Pilot
- **内容**：在两个旧工程 Seed（`SFQC9MERQW8`、`SFQUJBM6KCS`）× 三种规则策略（`G0 Random Legal`、`G1 Greedy Economy`、`G2 Public Hand Greedy`，无 LLM）上运行 6 条轨迹，执行恢复与备选分支审计。
- **核心发现**：
  - 共采集 **167 条状态记录**（117 有效策略决策、45 强制过渡、5 终局），对应 **159 个唯一完整语义状态与 159 个唯一 Observation**；
  - **18/18 checkpoint 恢复通过**；6 次备选分支尝试中 5 次真实执行并改变状态；新增 **4 个受限范围 QUALIFIED probe**（2 手牌 + 2 商店，与 A.5 分开保存）；
  - 覆盖差异明显：`G0`/`G1` 均止步于 Ante 1；`G2` 覆盖商店、手牌、盲注选择并到达 Ante 3（其中 1 条 `G2` 轨迹在 80 步环境动作上限处**预算截断**，非自然输局）；
  - 真实成本：累计 **539.792 s**（372 次 RPC、0 次 RPC 错误），单唯一有效决策状态采集均值 `C_capture = 4.029 s`，checkpoint `load` 均值 `C_restore = 1.059 s`。
- **边界**：两个 Seed 均已用于工程开发，且无多样 LLM 面板；因此仅支持工程可行性与小规模 1/2/4 步 smoke，**不能用于宣称预测效度**。
- **主要报告与表格**：
  - [stage_a6_final_report.md](BalatroCF/outputs/run_20261201_stage_a6_01/stage_a6_final_report.md)
  - [stage_a6_policy_comparison.md](BalatroCF/outputs/run_20261201_stage_a6_01/stage_a6_policy_comparison.md)
  - [stage_a6_state_coverage.csv](BalatroCF/outputs/run_20261201_stage_a6_01/stage_a6_state_coverage.csv) / [stage_a6_cost_breakdown.csv](BalatroCF/outputs/run_20261201_stage_a6_01/stage_a6_cost_breakdown.csv) / [stage_a6_qualified_probe_manifest.csv](BalatroCF/outputs/run_20261201_stage_a6_01/stage_a6_qualified_probe_manifest.csv)

---

## 3. 亟待团队讨论的开放问题（欢迎提意见）

目前项目处于 **Stage A.6 完成、Stage B 冻结前** 的关键决策点，特别欢迎成员就以下问题提出建议：

1. **研究主线聚焦（反事实配对 vs 1/2/4 步短续跑）**：
   - R0/R1 模拟器显示，在固定状态响应预算下，反事实配对会折半独立 parent 覆盖，导致 `CF-GAMMA` 未优于 `O-RAND`；而 Stage A.6 / Stage B 草案转向检验 **1/2/4 步局部短续跑测验** 在真实游戏状态上的增量预测价值。
   - 后续论文应更侧重“多步局部短测验的高效状态选择与预算权衡”，还是同时重新设计高产率/预算公平的反事实机制？
2. **长期效标的量程设计（Floor / Ceiling 问题）**：
   - Pilot-01 中所有已测模型在 20 个完整对局上均为 `0/20` 胜；Stage A.6 中 G0/G1 均止步于 Ante 1。
   - 在正式启动 Stage B 前，如何预注册一个既具区分度、又无 floor/ceiling 截断的独立长期效标（如 `defeated_blinds` / 特定 Ante 达标 / 连续得分量程），并在 range pilot 阶段完成检验？
3. **独立 Seed 与多样 Agent 家族规划**：
   - 正式验证需要严格的 Seed 留出与 Agent-family 留出，以及合理覆盖不同能力层级的模型/策略面板（避免全部触底或全部触顶）。哪些开源/闭源 LLM 与规则/搜索策略组合最适合构成我们的评估面板？
4. **状态来源与执行吞吐**：
   - 实测 Balatro Live RPC 采集与验证的墙钟成本主要消耗在实时引擎往返（`~4 s / 有效决策状态`），且中后期（Ante 3+）状态严重依赖更强采集策略。是否应继续在真实 Balatro 上扩采，还是配合更快的无头/模拟环境开展大规模方法对照？

---

## 4. 仓库目录结构

```text
.
├── README.md                          # 本文件：项目总览与阅读导航
├── 工作文档.md                         # 2026-12-10 跨设备完整交接说明
├── 包内清理与复现说明.md                # 离线归档范围、校验与复现边界说明
└── BalatroCF/
    ├── EXPERIMENT_PLAN.md             # 总体科学方案（EGCPD-1.1）
    ├── CODEX_NEXT_RUN.md              # 当前权威执行状态与停机边界
    ├── PROJECT_PROGRESS.md            # 最新进度摘要
    ├── AGENTS.md                      # 实验与工作区治理规则
    ├── NEXT_PHASE_PLAN.md             # 历史阶段规划参考
    ├── PLAN_CRITIQUE.md               # 方案批判性审视记录
    ├── 实验策略.md                     # 早期策略文档
    ├── 试验方案/验证阶段试验方案.md     # Seed-to-State 可行性与预测效度试验方案
    ├── 文献/文献概述.md                # 相关文献整理概述（PDF 存离线包）
    ├── configs/                       # 冻结协议配置（protocol_lock.json 等）
    ├── notes/                         # 文献阅读笔记与历史归档协议/Prompt
    ├── benchmark/                     # Python 评测代码包（balatro-cf >= Python 3.11）
    │   ├── pyproject.toml
    │   ├── src/balatro_cf/            # 核心源码（action_space, observations, rollout, scoring 等）
    │   ├── tests/                     # 单元测试套件
    │   └── outputs/pilot_01/          # Pilot-01 分析报告与关键图表
    └── outputs/                       # 各里程碑实验报告与轻量汇总表（不含原始日志）
        ├── stage_a_consolidated_report.md
        ├── run_20261129_stage_a5_live_01/
        ├── run_20261129_stage_a5_close_01/
        ├── run_20261201_stage_a6_01/  # 最新 Stage A.6 报告与 Stage B 草案
        ├── c_pilot_01/probe_9_28/     # D7 经济探针报告
        ├── egcpd/r0/run_20261009_r0_v3/
        └── egcpd/r1/run_20261009_r1_mechanism_sensitivity_v3/
```

---

## 5. 代码环境与离线测试复现

`BalatroCF/benchmark/` 要求 **Python >= 3.11**，可在任意机器上快速运行离线单元测试与数据集结构验证（无需安装 Balatro 游戏本体或 API Key）：

```bash
cd BalatroCF/benchmark
python -m venv .venv
# Windows PowerShell: .\.venv\Scripts\Activate.ps1
# Linux / macOS:      source .venv/bin/activate
python -m pip install -e ".[test]"
python -m pytest -q
balatro-cf validate-dataset
```

如需复现 Balatro Live 运行，请先阅读 [工作文档.md](工作文档.md) 中的新设备接续步骤与 [evaluation_protocol_v1.md](BalatroCF/outputs/run_20261129_stage_a5_close_01/evaluation_protocol_v1.md) 中的冻结版本指纹及测试存档隔离要求。
