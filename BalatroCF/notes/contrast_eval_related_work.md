# CAEV-0.1 最近邻文献与创新风险矩阵

**更新日期：2026-12-11｜状态：PRELIMINARY AUDIT（未完成全部全文与定理级检索）**

> 本文件整理与 `CAEV-0.1`（Contrast-Aware Evaluation of Long-Horizon Agents）最直接竞争或方法重叠的最近邻工作。除明确说明已核对的公开摘要/官方页面外，**不代表已完成全文或定理级核查，不得仅凭摘要宣称 novelty confirmed**。

---

## 1. 核心最近邻文献对照表

| 工作 | 必须逐项比较的内容 | 当前核验状态与边界 |
|---|---|---|
| [ACES: Agentifying AI Evaluation](https://openreview.net/forum?id=XSMfkHDSkU) | 任务选择、路径内停止、IPW、方差—成本条件；将 ACES 直接适配到配对差异 $D = Y_A - Y_B$ 是否已覆盖候选方法 | OpenReview 直达在审阅时不可访问；[公开审稿镜像](https://acceptodds.com/papers/iclr2027-55237) 提供相关讨论，全文、代码与定理待确认。**不可宣称论文已录用，也不可在未核对全文前宣称超越 ACES** |
| [EarlyEval](https://arxiv.org/abs/2609.02783) | 轨迹终局预测与阈值早停；其公开真实数据能否支持配对任务比较、未见模型家族留出及真实 token 成本口径 | 摘要已核对；数据实际可访问性、字段结构与许可条款待检查 |
| [RIDO](https://arxiv.org/abs/2410.13463) | 不同长度轨迹的自适应预算分配；与基于已观察前缀的路径内逐级继续有何本质差异 | 预印本摘要已核对；会议版本须另行核对 [NeurIPS 2023 页面](https://papers.neurips.cc/paper_files/paper/2023/hash/28312c9491d60ed0c77f7fff4ad86dd1-Abstract-Conference.html) |
| [Optimal Multi-Fidelity Best-Arm Identification](https://proceedings.neurips.cc/paper_files/paper/2024/hash/dc9e095f668044e7a0909a4ea3926beb-Abstract-Conference.html) | 多精度 BAI 的信息论下界与假设；轨迹前缀信息依赖（同一条轨迹逐层揭示）相对独立多精度查询是否产生实质理论区别 | 官方摘要已核对；定理级假设对照待做 |
| [STEP](https://tri-ml.github.io/step/) | 两策略二元成功率的序贯比较、错误率控制与停止规则 | 官方项目页已核对；连续奖励任务不能直接宣称原方法忠实复现，仅在二元效标等适用条件下比较 |
| [Designing Service Systems from Textual Evidence](https://arxiv.org/abs/2603.10400) | PP-LUCB、proxy/audit 两级审计、增广估计、anytime-valid 置信序列（CS）；作为最强两级审计基线 | 摘要检索已核对；先前讨论另提及 `2601.21471`，须按作者、标题与版本逐一核实两条记录，勿混淆引用 |
| [Multifidelity Approximate Bayesian Computation](https://doi.org/10.1137/18M1229742) 及 [MF-ABC-SMC](https://doi.org/10.1137/20M1316160) | 依据低精度观测动态决定继续概率、方差—成本优化的经典统计思想 | 摘要与文献页面已核对；必须进一步扩大检索至 multilevel / multiphase sampling 与 sequential missing-data 文献，避免重新发明已有估计量 |
| 项目既有文献库（AME、Agent Psychometrics、Cost-Efficient Estimation、DIVERT、CSO、CausalGame、Before They Can Solve 等） | 评测校准、任务选择、可执行环境、关键步骤与诊断效度 | 延续历史阅读笔记（[06_game_based_agent_evaluation_reading.md](06_game_based_agent_evaluation_reading.md) 与 [../文献/文献概述.md](../文献/文献概述.md)）；不将历史游戏/因果诊断结论与 B0-R 长期差异估计效标混同 |

---

## 2. 检索与创新性 Gate 纪律

1. **ACES 核查规则**：若在 B0-R 阶段仍无法获取 ACES 全文与代码，不阻塞一次有界的 B0-R 科学可行性实验，但 `PROJECT_PROGRESS.md` 中的创新性 Gate（`G4`）必须保持 `OPEN`，任何文档不得宣称新方法在理论或实证上超越 ACES。
2. **忠实复现 vs `inspired` 标注**：未能获得官方代码或完整算法细节的对照方法（如 ACES、PP-LUCB 变体等），在实验代码与报告中必须明确标注 `inspired` 并公开完整实现参数。
3. **离线文献 PDF 说明**：本仓库为轻量公开快照，不含受版权限制的论文 PDF 文件；历史 9–10 月整理的 14 篇游戏/因果评测论文 PDF 保存在完整离线交接包的 `BalatroCF/文献/` 与 `BalatroCF/Balatro_CF/` 中，在线阅读请直接使用上表及 [../文献/文献概述.md](../文献/文献概述.md) 中的公开 DOI / arXiv 链接。
