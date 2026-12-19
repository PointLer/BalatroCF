# Balatro-CF 工程模块与 Live 接入说明

> **版本与用途说明（2026-12-11 更新）**：
> 本代码包位于仓库的 `BalatroCF/benchmark/`（早期的 `llm_agent_eval_study/benchmark` 路径已废弃）。它既包含早期 Pilot-01 商店反事实评测骨架，也包含 Stage A.5 / A.6 的受限动作空间与采集/恢复工具（`action_space.py`、`decision_capture.py` 等）。
> 当前总体科学方案见 [../../EXPERIMENT_PLAN.md](../../EXPERIMENT_PLAN.md)（`CAEV-0.1`），当前执行授权状态见 [../../CODEX_NEXT_RUN.md](../../CODEX_NEXT_RUN.md)（`WAITING_FOR_AUTHORIZATION`）。

## 1. 离线验证（无需游戏、无需 API Key）

在 `BalatroCF/benchmark/` 目录下运行（Python `>=3.11`）：

```powershell
python -m pip install -e ".[test]"
python -m pytest -q
balatro-cf validate-dataset
balatro-cf smoke --output-dir outputs/balatro_cf_smoke
```

`smoke` 仅在内置 `scripted_fixture` 上运行离线基线以验证代码路径，**不能将输出当作真实模型或实验成绩**；若不打算保留临时产物，请勿将其提交到仓库或覆盖历史 run。

主要源码位于 `src/balatro_cf/`：

- `action_space.py` / `decision_capture.py`：Stage A.5 / A.6 受限动作空间、Observation 清洗与决策分类；
- `schemas.py` / `canonical.py`：case、action、run record 与规范化哈希；
- `rpc.py` / `runtime.py`：BalatroBot 本地 JSON-RPC 对接与运行时工具；
- `interventions.py` / `rollout.py`：单变量干预检查与条件 rollout 骨架；
- `agents.py` / `scoring.py` / `c_pred_pipeline.py` / `predictive_validity.py`：策略适配器、局部评分与分组留出分析工具。

## 2. 接入正版 Balatro（仅在获得明确授权且满足冻结协议时）

项目不分发正版游戏、模组或用户存档。按冻结协议 `BCF-A5-EVAL-v1.0`（[evaluation_protocol_v1.md](../../outputs/run_20261129_stage_a5_close_01/evaluation_protocol_v1.md)）核对环境指纹（历史实测：Balatro 11.5 r1 / Steam build `17459173`、Lovely `0.10.0`、Steamodded `26.829.0`、DebugPlus `1.5.3`、BalatroBot `1.5.1`）：

1. **安全启动方式（以 Stage A.6 实测为准）**：由用户本人通过正版 Steam 正常启动 Balatro，确认已切换至独立空白测试 Profile（如 `Balatro_CF_TEST`）且已关闭 Steam Cloud，停在 `MENU` 界面后再连接本地 JSON-RPC。
   - **不要默认使用历史文档中的 `uvx balatrobot serve --headless`**（在 Windows/Steam 环境下易触发子进程启动或 RPC health 超时，且可能绕过人工存档隔离确认）；
   - **禁止在已有游戏实例运行时自行拉起第二个 Balatro 进程**；
   - 运行前后必须记录用户主存档（如 Profile 1）的 SHA-256 哈希以确认零改动。
2. **只读预检**：

```powershell
balatro-cf rpc-health
```

在确认 `health=ok`、`rpc.discover` 与 `gamestate=MENU` 以及冻结 Deck/Stake（RED/WHITE）后，方可按已授权的新 run 协议执行采集或恢复检查。

## 3. 凭据与文件隔离纪律

- 所有外部模型 API Key 仅从受保护本机环境变量读取（如 `OPENAI_API_KEY`），严禁写入脚本、日志、报告或 Git。
- `src/balatro_cf/data/sample_cases.json` 为人工夹具；真实检查点 `.jkr` 与原始 `.jsonl` 日志不提交到公开 GitHub 仓库。
- 早期 Pilot-01 商店协议与标注说明保留在 [PROTOCOL.md](PROTOCOL.md) 与 [ANNOTATION_GUIDE.md](ANNOTATION_GUIDE.md) 供历史参考，不替代当前总体科学方案 [../../EXPERIMENT_PLAN.md](../../EXPERIMENT_PLAN.md)。
