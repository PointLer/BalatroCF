# Balatro-CF Benchmark 代码包

本目录（`BalatroCF/benchmark/`）存放 Balatro-CF 的工程评测代码包（`balatro-cf`，Python `>=3.11`），包含受限动作空间映射、Observation 清洗、RPC 客户端、存档恢复校验、评分与离线单元测试。

> **定位说明（2026-12-11 更新）**：
> - 本代码包最初构建用于商店反事实评测骨架（Pilot-01），后在 Stage A.5 / A.6 中扩展了受限局部动作空间与采集审计（冻结协议 `BCF-A5-EVAL-v1.0`，见 [evaluation_protocol_v1.md](../outputs/run_20261129_stage_a5_close_01/evaluation_protocol_v1.md)）。
> - 项目当前总体科学方案已调整为 **`CAEV-0.1`**（见 [../EXPERIMENT_PLAN.md](../EXPERIMENT_PLAN.md)），下一轮拟议离线实验 **Stage B0-R**（见 [../试验方案/B0R_CONTRAST_EVALUATION.md](../试验方案/B0R_CONTRAST_EVALUATION.md)）优先复用 `../outputs/egcpd/r0/r0_experiment.py` 精确三阶段模拟器，无需启动 Balatro 游戏。

## 相关文档

- [详细工程与接入说明](balatro_cf/README.md)
- [历史商店反事实预注册协议（Pilot-01 期）](balatro_cf/PROTOCOL.md)
- [三级复现与依赖说明](../../REPRODUCIBILITY.md)

## 离线代码自检（无需游戏或 API Key）

在 `BalatroCF/benchmark/` 目录执行：

```powershell
python -m pip install -e ".[test]"
python -m pytest -q
balatro-cf validate-dataset
```

- 历史 `pyproject.toml` 声明 `dependencies = []`（`test` extra 为 `pytest`），不随意升级破坏历史工程环境。
- 拟议 B0-R 模拟器分析额外需要 `numpy` / `scipy`，独立记录在 [requirements-b0r.txt](requirements-b0r.txt) 中。
- 内置样例 `src/balatro_cf/data/sample_cases.json` 均标记为 `scripted_fixture`，仅用于验证代码与评分管线，**不能写成真实实验结果**。
- 真实 Balatro Live 运行必须由用户手动通过正版 Steam 在确认的隔离测试 Profile 中启动并核对冻结版本指纹；**不默认使用 `--headless`，禁止自行启动第二个 Balatro 实例**。
