# Balatro-CF 项目进度

更新时间：2026-12-11
当前阶段：**Stage A.6 工程采集已完成；研究主线已调整为 `CAEV-0.1`（Contrast-Aware Evaluation of Long-Horizon Agents），下一轮离线科学可行性实验 Stage B0-R 等待用户明确授权。**

---

## 科学验收矩阵（CAEV-0.1 / Stage B0-R 起适用）

> 历史 EGCPD 证据标签（`C-DISC / C-CERT / C-PRED / C-INC`）保留为原历史阶段状态，不直接等同于下表新 Gate。A.6 当前结果仍是开发工程证据，不因文档更新自动升级结论层级。

| Gate | 当前状态 | 通过依据（待获得） |
|---|---|---|
| **A 工程** | `PASS_FOR_RESTRICTED_PROTOCOL` | A.5 / A.6 实际报告；局部恢复/重放证据，不泛化至完整动作空间或长期效度 |
| **B0-R 环境与真值** | `NOT_RUN_ON_REVIEWED_SNAPSHOT` | 新任务批次精确终局期望、独立枚举核验（容差 `1e-9`）、跨 `PYTHONHASHSEED` 稳定采样 |
| **G1 结构性排序失配** | `NOT_TESTED` | 精确短期代理期望与长期期望符号反转，在预注册分布中重复出现 |
| **G2 配对差异收益** | `NOT_TESTED` | 相同任务、成本与校准条件下的独立估计 vs 配对差异比较 |
| **G3 多阶段增量** | `NOT_TESTED` | 相对优化配对两级审计、固定截断与 ACES 适配的成本—可靠性实测优势 |
| **G4 理论与创新性** | `OPEN` | 真实分离条件、反例与最近邻文献逐条对照；候选方差分解不直接宣称新定理 |
| **G5 真实 Agent 泛化** | `NOT_TESTED` | 合法公开完整轨迹或授权 live 实验、未见家族/任务留出、真实在线成本口径 |
| **ICML 2027** | `CONDITIONAL` | 2026-12-21 内部 Go/No-Go 评审；科学信号不足则停止冲刺 |

**报告统计单位纪律**：环境状态记录、唯一有效决策状态、可恢复候选根、受限认证 probe、独立任务批次、独立策略家族必须分别统计，不得混算或跨批次不加去重地直接相加。

- **下一轮拟议实验**：[试验方案/B0R_CONTRAST_EVALUATION.md](试验方案/B0R_CONTRAST_EVALUATION.md)（状态：`WAITING_FOR_AUTHORIZATION`；拟议预算 4 小时 CPU 离线墙钟，0 live Balatro / 0 新游戏 Seed / 0 LLM API / 0 GPU 训练）。
- **下次决策节点**：2026-12-21 内部 Go/No-Go（依据 E1/E2 实证结果、最强基线比较与最近邻文献创新性审查）。

---

## Stage A.6 — Decision Probe Acquisition and Cost Pilot（已完成，工程基线）

- Run：`outputs/run_20261201_stage_a6_01/`；冻结协议 `BCF-A5-EVAL-v1.0`，游戏/模组/共享运行时代码指纹一致。
- 用户手动通过 Steam 打开游戏后，复用该进程；RPC health、22 项 discovery 和 MENU 检查通过。Deck/Stake 按冻结配置为 RED / WHITE。
- 存档隔离：Profile 1 的 `profile.jkr`、`save.jkr`、`meta.jkr` 在运行前后均与用户接受的基线字节一致。Profile 2 (`Balatro_CF_TEST`) 的活动选择和 Steam Cloud 关闭由用户确认，未独立解码；本轮在 Profile 2 创建了实验存档。
- 完成六条既定轨迹：`SFQC9MERQW8` 的 G0/G1/G2；`SFQUJBM6KCS` 的 G1/G2/G0。均为规则策略、非 LLM。五局自然失败；第二 Seed 的 G2 轨迹在 80 次环境动作上限处**预算截断**，最高到 Ante 3，不能当作自然败局。
- 状态与统计分母：共 **167 条状态记录**（**117 条有效策略决策记录**、45 条强制过渡、5 条终局记录），对应 **113 个唯一有效决策语义状态**、**159 个唯一完整语义状态与 159 个唯一 Observation**；4 组状态有跨记录重复（共 8 条重复记录），没有 Observation hash 对应多个语义状态哈希。以上分母均来自同一两 Seed 六轨迹，**不可解读为 113 个独立统计样本**。
- 实际阶段覆盖：G0/G1 仅到 Ante 1 的手牌/盲注选择；G2 覆盖商店、手牌、盲注选择和结算，达到 Ante 3。G2 状态覆盖更丰富是本批次描述性结果，不是策略优劣或长期能力结论。
- 恢复与受限认证：**18/18 次 checkpoint 恢复检查通过**（对应候选清单中的 **10 个唯一候选根**，不可解读为 18 个独立语义根）；6 次备选分支尝试中 5 次真实执行并改变引擎状态，1 次无预先登记且已执行动作的 checkpoint。新增 **4 个受限动作协议下的 QUALIFIED probe**；A.5 既有 3 条 QUALIFIED 与 12 条 PARTIAL 保持独立（不直接合并宣称 7 个跨批次独立认证题）。
- 成本（带口径限定）：累计 A.6 预算 **539.792 s / 3600 s**；**372 次 RPC**、0 次 RPC 错误、203 次状态改变 RPC 尝试、167 次环境动作尝试。
  - `C_capture = 4.029 s` / 唯一有效决策状态（仅含轨迹墙钟 `455.281 s / 113`，不含恢复/分支审计）；
  - `C_restore = 1.059 s` / 通过的 checkpoint（仅为 18 次 `load` RPC 阻塞均值，不含后验状态/哈希核验，不解释为网络延迟）；
  - `C_qualification = 134.948 s` / 新增 probe（全生命周期均值 `539.792 s / 4`，含前置诊断，非边际认证成本）。
- 执行器在采集、恢复审计和安全回到 MENU 后，仅于离线汇总阶段因 `checkpoint_rows` 未定义退出。原始数据完整；仅修复运行范围内的汇总代码，并通过 `py_compile` 与离线重建，未重跑游戏。
- 结论边界：工程上已证明可从固定 Seed 获取多阶段、可恢复、可执行的真实状态；两个 Seed 均为旧工程 Seed，不能作为 held-out 样本，不支持预测效度结论。历史 Stage B 离线草案 `outputs/run_20261201_stage_a6_01/stage_b_proposed_protocol.md` 保留只读归档，不自动启动。

---

## A.5 冻结基线（只读保留）

- 协议：`outputs/run_20261129_stage_a5_close_01/evaluation_protocol_v1.md`（`BCF-A5-EVAL-v1.0`）。
- A.5-Close 继承报告记载 67 项自动测试通过，并认证 3 条受限 QUALIFIED probe 记录；A.5-Live 另有 12 条 PARTIAL 候选、1/2/4 步短续跑与 5/5 后继重放结果。Stage A.6 与后续实验不覆盖或重新解释这些历史结果。
- 认证仅适用于明确列出的状态/动作范围，不代表完整 Balatro 动作空间认证，也不代表所有 checkpoint 均严格 raw-hash 无差异等价（`SELECTING_HAND` 空非活动区域序列化差异已明确记录）。
