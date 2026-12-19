# Reproducibility & Distribution Guide (三级复现说明)

**更新日期：2026-12-11｜适用范围：`PointLer/BalatroCF` 公开仓库与离线完整交接包**

本仓库有意采用**轻量公开快照**策略，以避免把约 2.14 GB 原始轨迹日志、存档检查点与受版权限制的文献 PDF 推入 Git 历史。为避免复现口径混淆，以下明确区分三个复现层级，并逐项列出公开仓库中有意省略的历史原始资源。

---

## 一、三级复现边界

### Level 1：公开轻量 GitHub 快照（开箱可读 + 基础离线代码自检）
可直接在本仓库内完成：
1. 阅读全部当前科学方案（[BalatroCF/EXPERIMENT_PLAN.md](BalatroCF/EXPERIMENT_PLAN.md)）、执行边界（[BalatroCF/CODEX_NEXT_RUN.md](BalatroCF/CODEX_NEXT_RUN.md)）、进度与验收矩阵（[BalatroCF/PROJECT_PROGRESS.md](BalatroCF/PROJECT_PROGRESS.md)）、红队审查（[BalatroCF/PLAN_CRITIQUE.md](BalatroCF/PLAN_CRITIQUE.md)）、文献矩阵（[BalatroCF/notes/contrast_eval_related_work.md](BalatroCF/notes/contrast_eval_related_work.md)）及各里程碑报告与汇总 CSV。
2. 运行 `BalatroCF/benchmark/` 的离线代码与单元测试（Python `>=3.11`）：
   ```powershell
   cd BalatroCF/benchmark
   python -m pip install -e ".[test]"
   python -m pytest -q
   balatro-cf validate-dataset
   ```
   > 注意：不能把历史报告中的“67 项测试通过”当作当前环境已运行通过的声明；在新环境必须实际运行并记录当前结果。
3. 直接导入 R0 精确三阶段采购模拟器模块 `BalatroCF/outputs/egcpd/r0/r0_experiment.py`（依赖 `numpy` / `scipy`，见 [BalatroCF/benchmark/requirements-b0r.txt](BalatroCF/benchmark/requirements-b0r.txt)）进行独立离线模拟分析。

### Level 2：完整离线交接包（历史原始日志与全量审计重建）
完整离线交接包（约 2.14 GB，含 8,905 条 SHA-256 记录于 `文件校验清单.csv`）额外包含全部原始运行证据，用于审计或重建 R0/R1/Stage A/A.5/A.6 历史过程。

**公开快照中有意省略、但在历史报告内部被引用的原始文件路径清单**（不代表数据丢失，请勿伪造占位文件）：

| 历史运行 / 模块 | 公开快照中省略的路径或文件类型 | 说明与恢复方式 |
|---|---|---|
| **R0 (`run_20261009_r0_v3`)** | `RUN_MANIFEST.json`、`r0_protocol_lock.json`、`confirm/candidate_relations.jsonl`、`confirm/selected_panels.jsonl`、`confirm/split_provenance.jsonl`、`confirm/predictions_before_labels.jsonl`、`confirm/prediction_results.csv`、`dev/` | 仅保留 `R0_REPORT.md` 与轻量汇总 CSV（`method_summary.csv` 等）；完整原始数据位于离线包。另注：原 R0 候选生成因无序 `set` 迭代存在跨进程顺序差异，绝不重写覆盖历史 R0 结果 |
| **R1 (`run_20261009_r1_mechanism_sensitivity_v3`)** | `r1_relational_predictions.csv`（8.45 MB）、`confirm/prediction_results.csv`、`raw/`、`dev/` 及失败的早版 `v1`/`v2` 目录 | `r1_experiment.py` 中的 `audit_r0()` 明确依赖上述省略的 R0 历史原始文件，因此在仅持有公开快照时**不可直接承诺运行旧审计入口** |
| **Stage A.6 (`run_20261201_stage_a6_01`)** | `data/full_game_runs.jsonl`、`data/a6_decisions.jsonl`、`logs/rpc_cost_log.jsonl`、`checkpoints/*.jkr`、`runtime/save_guard_*.json`、`scripts/`、`config/` | 仅保留权威最终报告、策略比较、覆盖/成本/候选 CSV 与 Stage B 草案；全量 RPC/轨迹/存档哈希证据见离线包 |
| **Stage A / A.5 (`outputs/run_202611*`)** | 95 个中间 Stage A readycheck 目录、`checkpoints/*.jkr`、`raw/`、`logs/`、`runtime/` | 已由 `outputs/stage_a_consolidated_report.md`、`stage_a5_close_report.md` 与 `evaluation_protocol_v1.md` 汇总留存 |
| **Pilot-01 (`benchmark/outputs/pilot_01`)** | 原始 `.jsonl` / `.json` / `.jkr` / `.log` | 保留全部 `.md` 分析报告、汇总 CSV 与 `figures/*.png` |
| **文献 PDF 与校验表** | `BalatroCF/文献/*.pdf`、`BalatroCF/Balatro_CF/*.pdf`、`文件校验清单.csv` | PDF 在完整离线包中；在线请通过 arXiv / DOI 链接访问 |

**从完整离线包恢复并校验**：获取离线交接包后，在 PowerShell 中按 `文件校验清单.csv` 使用 `Get-FileHash -Algorithm SHA256` 逐项核对，不覆盖已冻结历史 run。

### Level 3：新实验 Stage B0-R（仅在用户明确授权后独立运行）
- **独立性**：拟议 Stage B0-R（[BalatroCF/试验方案/B0R_CONTRAST_EVALUATION.md](BalatroCF/试验方案/B0R_CONTRAST_EVALUATION.md)）仅导入 `BalatroCF/outputs/egcpd/r0/r0_experiment.py` 中的纯模拟器类与函数（`Environment`, `State`, `Policy`, `policy_library`, `Responder`, `evaluate_policy`, `roots`, `after`, `successors`），新建独立的确定性采样与评分脚本，**不依赖上述被省略的历史 manifest 或原始 JSONL**，也无需安装 Steam、Balatro 或任何付费 API。
- **依赖环境**：Python `>=3.11`，另安装 [BalatroCF/benchmark/requirements-b0r.txt](BalatroCF/benchmark/requirements-b0r.txt)（2026-12-11 在本机实测版本：`Python 3.11.7`、`numpy 1.26.4`、`scipy 1.17.0`、`pytest 7.4.0`、`scikit-learn 1.2.2`）。
- **确定性修正**：R0 历史代码中无序 `set` 迭代的问题只在新 B0-R 脚本中通过排序后确定性 RNG 修正，并需在至少两个不同 `PYTHONHASHSEED` 下验证任务与策略对 manifest 一致，**严禁改写历史 R0/R1 产物**。
- **输出隔离**：授权后新建 `BalatroCF/outputs/run_<timestamp>_stage_b0r_01/`，禁止写入或覆盖历史 run 目录。

---

## 二、公开仓库与 ICML 2027 投稿治理注意

1. **匿名性与可见性**：本仓库（`PointLer/BalatroCF`）目前为**公开且可识别作者账户**的研究仓库，包含未发表构思与部分历史报告中的旧设备路径记录。**不得将本带身份仓库直接作为双盲审稿的匿名补充材料链接提交**；团队需在正式投稿前决定是否制作完全脱敏的匿名归档或调整公开范围（不要由自动化工具擅自更改仓库可见性或删除历史）。
2. **数据与代码许可**：公开新外部轨迹（B1 阶段）前须核查原始数据集许可证与访问条款；严禁提交任何 `.secrets/`、API Key、用户真实游戏存档或私人路径。
3. **ICML 2027 节点与政策核查**：
   - 参考 [ICML 2027 官方 CFP](https://icml.cc/Conferences/2027/CallForPapers)：摘要截止 **1 月 14 日 23:59 AoE**（北京时间 1 月 15 日 19:59），全文截止 **1 月 22 日 23:59 AoE**（北京时间 1 月 23 日 19:59）；建议作者在 **12 月 31 日 AoE** 前完成 OpenReview 账号准备。
   - 项目内部科学 Go/No-Go 节点为 **2026-12-21**，不构成必须投稿的承诺。
   - 投稿前须按 ICML 2027 官方最新政策逐项核对匿名投稿、AI 辅助使用披露、补充材料与可复现性清单要求。
