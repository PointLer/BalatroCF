# Stage A.6 执行报告

## Material Passport

- Origin Skill: academic-research-suite / experiment-agent
- Origin Mode: run
- Origin Date: 2026-12-01
- Verification Status: VERIFIED_FROM_LIVE_RAW_RECORDS; OFFLINE_CLOSEOUT_REBUILT_AFTER_SUMMARY_BUG
- Version Label: exp_result_v2

## Latest status — Stage A.6 completed

The user opened Balatro through Steam in the confirmed `Balatro_CF_TEST` profile. Attached to that existing process; RPC health=`ok`, live discovery returned 22 methods, and gamestate was `MENU`. All six frozen seed-policy traces ran under `BCF-A5-EVAL-v1.0`, RED Deck / WHITE Stake. The protocol, game, mod and shared runtime fingerprints matched. No LLM or new seed was used.

**Observed result:** 5 natural losses; the second-seed G2 trace reached the per-trace cap of 80 environment actions at Ante 3 and is budget-censored, not a natural loss. Across the two G2 traces there were 13 defeated-blind events; G0/G1 ended at Ante 1 without a defeated-blind event. The run captured 167 records, including 117 effective policy decisions, 45 forced transitions, and 5 terminal records. There are 159 unique full semantic states and 159 unique observations; 4 semantic-state groups recur (8 repeat records), with no observation mapping to multiple semantic hashes.

**Reproducibility and qualification:** 18/18 saved checkpoints restored with matching hashes/action sets; 5 of 6 attempted alternate branches executed and changed the engine state. Four new restricted-scope probes qualified (two hand states and two shop states). The inherited A.5 set remains separate: 3 prior QUALIFIED / 12 PARTIAL. This does not certify the full Balatro action space.

The 159-row candidate manifest classifies 4 states as QUALIFIED, 2 as RESTORABLE, 46 as PARTIAL, and 107 as CAPTURED. These labels are outcome-priority classes. There are 18 PASS restore-audit rows, mapping to 10 unique candidate rows with a non-empty `restore_status=PASS`; do not read the 18 checkpoint files as 18 independent semantic states.

**Cost and integrity:** cumulative live budget used 539.792 s of 3600 s (3060.208 s remaining); 372 RPC calls, zero RPC errors, 203 state-changing RPC attempts, and 167 environment-action attempts (162 trajectory actions + 5 alternate branches). Profile 1 profile/save/meta SHA-256 values still match the accepted baseline after the run; Profile 2 save was created during the run. Exact hashes are in `runtime/save_guard_before_resume_20261201_02.json` and `runtime/save_guard_after_collection.json`.

**Unit costs (with scope):** `C_capture=4.029 s` per unique effective decision state (455.281 s summed trace wall / 113 unique full semantic decision states; excludes restore/branch validation). `C_restore=1.059 s` per PASS checkpoint is only the mean of the 18 `load` RPC blocking times (19.060 s total); it excludes the following gamestate/hash verification. `C_qualification=134.948 s` per new qualified probe uses the full 539.792-second A6 lifecycle / 4 probes, so it is a conservative lifecycle average that includes earlier runtime startup diagnostics, not an incremental marginal cost.

The runner completed the live work, safe-menu cleanup, restores and branch audit, then exited nonzero in report generation because `summarize_records()` referenced an undefined `checkpoint_rows`. The raw records were retained. A narrow reporting-only fix and `scripts/rebuild_a6_summaries.py` regenerated the CSV summaries offline; no game was rerun. The live experiment itself had zero RPC/action-gate errors. Stage B remains a proposal and was not run.

### Current gates

| Gate | Status | Evidence |
|---|---|---|
| A.6-1 runtime/protocol/save guard | PASS | Live health/discovery/MENU; frozen fingerprints; Profile 1 hashes unchanged. Active Profile 2/Cloud-off selection remains user-confirmed, not independently decoded. |
| A.6-2 first-seed G0/G1/G2 | PASS_WITH_G2_NATURAL_LOSS | 3/3 rows; all natural outcomes; 50 effective decision states across the three traces. |
| A.6-3 second-seed G1/G2/G0 | PASS_WITH_G2_BUDGET_CENSOR | 3/3 rows; 2 natural losses, 1 G2 trace at the 80-action cap. |
| Checkpoint recovery | PASS | 18/18 restore checks. |
| Alternate branch execution | PARTIAL | 5 engine branches executed; 1 did not have a predeclared checkpoint with an executed action. |
| New A.6 qualification | PASS_FOR_RESTRICTED_PROTOCOL | 4 new QUALIFIED, restricted to recorded states/actions. |
| Stage B / predictive validity | NOT_AUTHORIZED / NOT_TESTED | Offline proposal only; no LLM or prediction fit. |

### Stage B readiness decision

The pool is adequate for a small **engineering/mechanics** smoke of 1/2/4-step prefixes, but not for predictive-validity claims. Only two already-used engineering seeds and three deterministic rule policies are represented; the A6 G2 long trace is censored. A future Stage B needs a frozen independent-seed split, distinct Agent families, and a separate outcome-range pilot. This report does not authorize those runs.

## Historical initial block record (superseded by the latest status above)

The following original report text is retained to preserve the chronology of the pre-collection runtime block. Any old status or stop instruction below is historical; the completed live Stage A.6 result at the top is authoritative.

- **ID**: `run_20261201_stage_a6_01`
- **Type**: generic (Balatro runtime and decision-state acquisition)
- **Status**: blocked_runtime_health_timeout_before_collection
- **Command**: initial read-only preflight; resumed direct cached-Python BalatroBot 1.5.2 startup had a 30-second health timeout; executor not invoked
- **Working Directory**: `D:\D_Desktop\CDC23重投\BalatroCF`
- **Duration**: 53.409 seconds cumulatively charged; 3546.591 seconds remain in the original 3600-second cap
- **Exit Code**: 0 for the initial read-only preflight; launcher health gate failed; no collection-run exit code because executor was not started

### Output Files

| File | Size |
|---|---:|
| `runtime/save_guard_resume_recheck.json` | 2,719 bytes |
| `logs/rpc_cost_log.jsonl` | 1,938 bytes (3 calls; first preflight only) |
| `stage_a6_state_coverage.csv` | 1,570 bytes |
| `stage_b_proposed_protocol.md` | 5,466 bytes (offline draft only) |

### Output Summary

The first preflight passed read-only; the resume profile audit stopped before any new RPC. A.6 collection outputs contain zero new trajectories, decision observations, checkpoints, restores or qualifications.

### Anomalies Detected

Profile 1 `profile.jkr` hash and size changed after the previous snapshot, while its `save.jkr` and `meta.jkr` remain byte-identical. The cause and semantic effect are unknown; no game write was made after detecting it.

**Run ID:** `run_20261201_stage_a6_01`  
**当前状态:** `BLOCKED_PROFILE1_PROFILE_JKR_HASH_CHANGED_BEFORE_RESUME`  
**本轮结论范围:** 本轮完成版本/协议核验与只读 live RPC 预检；未开始任何新局、决策状态采集、checkpoint save/load 或动作分支。因此本报告不把 A.5 历史状态当作 A.6 新结果。

## 首次 preflight 摘要（历史；当前状态见本报告顶部与末尾）

冻结环境指纹与 `BCF-A5-EVAL-v1.0` 一致。当前 BalatroBot RPC 在端口 12346 返回 health=ok、OpenRPC 1.3.2，当前 gamestate 为 MENU；只读预检共 3 次 RPC、0 次状态改变、0 次环境动作，墙钟 0.610 秒。live 菜单暴露的 Deck/Stake 字段为 RED/WHITE，但本轮没有开始新局，也没有新 seed 运行。

**未开始轨迹的原因：** 当前 Balatro 进程 `Balatro.exe`（PID 20712，父进程 `steam.exe`）仍运行于现有 Steam 用户档案，主窗口句柄为 0。档案目录只有 `1/`，且包含既有 `save.jkr`、`profile.jkr` 与 `steam_autocloud.vdf`。BalatroBot 的 live discovery 没有 profile 切换接口。启动新 seed 会写入当前档案；为遵守“不修改用户存档”，本轮不在该档案上调用 `start`，也不启动第二个 Balatro 进程。

该安全判断由只读进程、目录和 RPC 证据支持；health/discover/gamestate 均不是状态改变 RPC。用户存档文件时间戳在预检前后未变化。后置 SHA-256 快照在 `runtime/save_guard_snapshot_after_preflight.json`；没有预检前内容哈希，故不声称完成文件级 before/after hash 比较。

## 首次 preflight Gate 状态（历史）

| Gate | 状态 | 证据与边界 |
|---|---|---|
| A.6-1 预检查 | PASS（只读项） | 版本/冻结协议指纹一致；health、rpc.discover、gamestate 成功；live 阶段 MENU；RED/WHITE 字段可见。档案隔离未满足，故不能进入采集。 |
| A.6-2 第一 seed 的 G0/G1/G2 | BLOCKED | 0 条轨迹；没有调用 `start`，没有新 observation。 |
| A.6-3 第二 seed 的 G0/G1/G2 | NOT_STARTED | 第一批未执行；未换 seed、未追加批次。 |
| checkpoint 保存/恢复认证 | NOT_TESTED | 0 次 A.6 save/load；继承 A.5 证据不重复计入。 |
| 新 probe 资格判定 | NOT_TESTED | 本轮新增 QUALIFIED=0；历史 3 QUALIFIED、12 PARTIAL 仅作 A.5 inherited baseline。 |
| Stage B | OFFLINE PROPOSAL ONLY | 只写拟议协议，不执行测验、模型、拟合或预测效度分析。 |

## 对 Stage A.6 验收问题的回答（本轮尚无新增状态）

1. **稳定获得真实多动作状态：** 本轮不能判断；RPC 可用，但未启动新 seed 轨迹。
2. **SHOP 与手牌阶段覆盖：** A.6 新覆盖为零。继承 A.5 有真实 SHOP 与 SELECTING_HAND 记录，但不能视为本轮复核。
3. **重复状态：** 15 条 A.5 manifest 记录中仅 4 条具有可比较的真实 64 个十六进制字符根状态哈希，且这 4 个哈希互异；其余占位/来源缺失使总体重复率不可计算。A.6 无新状态。
4. **策略分布差异：** 本轮 G0/G1/G2 运行数均为 0。A.5 候选主要来自 G2，不能从中得出三种策略的分布差异。
5. **短续跑候选：** A.5 已有 1/2/4 步及 5/5 后继重放证据，但 A.6 未新增/恢复验证；不是新的 A.6 通过结果。
6. **成本：** 首个 health 到 gamestate 的只读预检为0.610秒、3次RPC，客户端阻塞合计0.141秒。随后运行链诊断及一次30秒 health timeout 计入A.6预算；当前累计计费53.409秒，剩余3546.591秒。A.6新候选为0，故`C_capture`、`C_restore`、`C_qualification`均未定义。详细分项见`stage_a6_cost_breakdown.csv`。
7. **状态池是否足以做小规模 Stage B：** NO-GO。A.6 没有增加样本；3 个历史 QUALIFIED probe 数量少、Seed 已使用，且缺少新策略覆盖。它们可以支持工程 smoke 设计，不能支持 Stage B 的外部预测结论。
8. **是否需要新增 Seed、增强 G2 或更快模拟器：** 当前证据不支持先做这些扩张。首要缺口是隔离的可写档案。档案隔离后先完成冻结的六格 A.6；之后按真实状态产率再决定是否需要模拟器或更多状态来源。

## 首次 preflight 成本与运行账（后续累计见 stage_a6_cost_breakdown.csv）

- A.6 RPC：`health`、`rpc.discover`、`gamestate` 各 1 次；3/3 成功；均只读。
- A.6 状态改变 RPC：0；环境动作：0；政策选择：0；seed 轨迹：0；checkpoint save/load：0；分支认证：0。
- 首次 health：`2026-12-01T03:24:13.702087Z`。初次 preflight RPC ledger 墙钟0.610秒。本轮后续诊断追加计费后总预算使用53.409秒、剩余3546.591秒；不得重置预算。
- Balatro 当前由 Steam 启动，父 PID 为 Steam；RPC live 成功，故不以“RPC 未监听”或模组缺失作为阻塞解释。
- CLI 缓存版本 1.5.2 与游戏内 Mod 1.5.1 分别记录；本轮没有下载、升级、降级或重装依赖。
- 运行命令、代码/环境 SHA、每次 RPC、存档只读快照与原始 preflight 位于本 run 的 `RUN_MANIFEST.md`、`runtime/`、`logs/`、`config/`。

## 续跑隔离复核（2026-12-01 04:09 UTC）

用户报告已创建并切换至空白档案 `Balatro_CF_TEST`、关闭 Steam Cloud、正常退出游戏。恢复运行前只读检查发现 `2/` 新档案目录、`settings.jkr` 在 04:07Z 左右更新，当前 Balatro 进程与 RPC 监听均不存在。Profile 1 的 `save.jkr` 和 `meta.jkr` SHA-256 与先前 A.6 存档保护快照完全一致；但 `1/profile.jkr` 从 5533 字节变为 5503 字节，哈希由 `1A88047A…10147FA` 变为 `E2F00FD2…ABF66CFF`，mtime 更新至 `2026-12-01T04:06:46.715977Z`。完整值见 `runtime/save_guard_resume_recheck.json`。

该 `profile.jkr` 变化发生在用户切换/正常退出之后、A.6 恢复 RPC 之前；本轮没有发起任何 RPC 或游戏写入，不能归因其来源，也不能判断其语义是无害元数据还是进度内容。Settings 更新和 `2/` 目录与 Profile 2 被建立相符，但本轮没有解码 active-profile 值；Steam Cloud 关闭目前由用户报告，未独立读取其设置。因此存档隔离尚未通过，按停止条件没有启动运行器。

## 下一步唯一必要条件（历史内容；已被下方最新续跑状态取代）

继续前需要先由用户解释/核实 `Profile 1/profile.jkr` 的变化：若有可信备份，可由用户自行恢复 Profile 1 并验证；若这是预期且可接受的 profile metadata/progress 更新，请明确确认允许该已发生的变化，并让 Profile 2 保持活动。之后我再只读核实 active profile 与 Profile 1 三个文件的稳定哈希，并确认 Steam Cloud 状态；通过前不发 RPC、不启动游戏、不恢复采集。不要让我或 Codex 移动、覆盖或猜测性修复 Profile 1 文件。

在此人工隔离完成前，Stage A.6 保持未完成；不启动 Stage B。收到隔离完成确认后继续本 run 的 A.6，不更换 seed、策略、protocol 或预算。

## 续跑运行链更新（2026-12-01）

用户已明确接受 Profile 1 `profile.jkr` 之前的变化。新只读基线记录在 `runtime/save_guard_post_confirmation_baseline.json`；再次离线检查显示冻结协议 SHA、环境 manifest 和源码指纹一致。

初始 `uvx` 无法查询解释器（Windows `os error 5`）。同一缓存 Python 3.13.3 + 本地 BalatroBot CLI 1.5.2 的直接 `python -m balatrobot --help` smoke 通过。实际 hidden 服务启动于 `2026-12-01T05:47:28.067Z`，短暂拉起 Balatro 进程；但30秒内没有 RPC health，CLI 清理了子进程。端口12346未监听，本次没有新 Lovely/BalatroBot加载日志。该日志缺失不单独证明组件未安装。详见 `runtime/launch_command.json`、`runtime/server_start_diagnostic.json` 及 stdout/stderr 原始日志。

启动失败后只读核验发现 Profile 1 profile/save/meta、Profile 2 profile/meta 与 settings 均匹配新基线；Profile 2 `save.jkr` 仍不存在。A6 executor未调用；seeded start=0、动作=0、新决策 observation=0、新checkpoint=0、新QUALIFIED=0。原始 RPC ledger 仍为首次只读 health/discover/gamestate 共3次；BalatroBot启动器内部 health 重试次数未记录，标为 unknown。

累计预算核算：0.610087839秒初始 preflight + 16.3秒失败的 uvx 启动 + 1.0秒两次 CLI help smoke + 4.8秒直接 CLI help smoke + 30.6989055秒服务 health timeout = 53.408993339秒；剩余3546.591006661秒。新阻塞是 BalatroBot child-launch/RPC health，不是存档隔离。下一步只需要用户通过 Steam 正常打开 Balatro、确认空白 profile仍活动并停在标题菜单；届时先重新核验Profile 1哈希与live health/discover/MENU/RED/WHITE，再接入同一run的A6执行器。不得再次启动隐藏子游戏或启动Stage B。
