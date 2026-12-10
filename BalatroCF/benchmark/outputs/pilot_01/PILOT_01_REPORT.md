# Balatro-CF Pilot-01 Gate Report

> **Latest phase status (2026-09-15): `REVISE_SUPPLEMENTAL_DESIGN`.** The H3
> supplemental section dated 2026-09-15 is authoritative for the current phase;
> historical gate sections below are retained only for provenance.

## Historical status — 2026-09-13

`READY_FOR_EXPLORATORY_H1_H2`（pilot-level only; external API excluded）。Qwen3 4B no-think 与新增 Qwen2.5-7B 均完成 frozen CF/ordinary/full-game；Qwen2.5-7B 的 CF 提供了小幅真实模型梯度（regret 0.0556，flip 0.8333），但 ordinary 仍 ceiling、full-game primary win 仍 floor-censored。No frozen benchmark or scoring artifact was changed.

See `LOCAL_MODEL_DEPLOYMENT.md`, `FULL_GAME_INTERFACE_AUDIT.md`, `analysis/metrics_by_system.csv`, `analysis/exploratory_rank_stability.csv`, and `analysis/exploratory_cost_summary.csv` for current evidence. Historical gate sections below are retained for provenance.

> Historical freeze decision: `READY_FOR_AGENT_EVAL` after freeze run `run_20260911_freeze_stage2_v2` (2026-09-11). API models remain unrun; Qwen3-4B and Qwen2.5-7B local evaluations are recorded in the dated run files below.

## Task A — shared runtime modes

- Added `balatro-cf runtime --mode experiment` and `balatro-cf runtime --mode watch` in [`runtime.py`](../../src/balatro_cf/runtime.py). Both modes share the same BalatroBot/RPC, checkpoint, action and scoring path; only rendering, speed and observability flags differ. Watch logs/screenshots are isolated under [`outputs/watch/`](../watch/).
- Five existing real checkpoints were replayed with the same `next_round` trace in both modes. Normalized successor hashes matched **5/5**; details are in [`MODE_EQUIVALENCE_REPORT.md`](../watch/mode_equivalence_20260911/MODE_EQUIVALENCE_REPORT.md).
- Runtime wrapper tests: `3 passed`; the existing Stage 0 result was not rerun.

## Revised pair design and frozen benchmark

| 项目 | 真实结果 | 状态 |
|---|---:|---|
| 新增候选 base checkpoints | 47（两个新 run：22 + 25） | <span style="color:#389e0d;">PASS</span> |
| 累计候选 pair | 67（初始 20 + revised 47） | <span style="color:#389e0d;">PASS</span> |
| intervention families | 全候选：56 `money_threshold_joker`、2 `money_threshold_other_card`、9 `money_threshold_consumable`；新增批次：38 Joker、9 consumable | <span style="color:#389e0d;">记录完整</span> |
| 独立 reference | frozen 候选全部 20 continuations/action，36 rows、0 continuation failure；protocol horizon、policy、value、CI 与 inclusion rule 未改 | <span style="color:#389e0d;">PASS</span> |
| frozen pair gate | 12/67 pair 通过；55 排除 | <span style="color:#389e0d;">PASS</span> |

首批 16 个失败 pair 的逐例分析见 [`PAIR_FAILURE_ANALYSIS.md`](./PAIR_FAILURE_ANALYSIS.md)：10 个是 reference best action 未翻转，6 个是 action-value CI overlap。修订批次保留所有拒绝记录；新增消费牌 family 主要因冻结 continuation 不使用新买入的 consumable 而未进入 frozen set。冻结集合目前全部为真实可执行的 Joker money-threshold pairs，不能把 family 多样性误读为已经解决了 intervention-family limitation。

冻结产物集中在 [`run_20260911_freeze_stage2_v2`](./run_20260911_freeze_stage2_v2/)：包含 201 行 checkpoint/intervention manifest、67 行 reference summary、36 行（base/causal/control）20-continuation reference、36 个 schema-valid frozen cases，以及锁定环境版本与 hash。`frozen_cases.json` 已验证可直接被 `balatro-cf validate-dataset` 和后续 `balatro-cf run --cases` 加载。

## Current decision

`READY_FOR_AGENT_EVAL`

该 Gate 只表示可复现 runtime、pair、reference 与 frozen benchmark 已达到当前 pilot 的 12-pair 门槛；尚未运行正式 API 模型、Qwen、本地模型 ranking、full-game、H1、H2 或 H3。下一步最小动作是使用 [`frozen_cases.json`](./run_20260911_freeze_stage2_v2/frozen_cases.json) 开始 Agent adapter 评测，并保持 `run_20260911_freeze_stage2_v2` 的版本/hash 不变。

> Historical Stage 2 run: `run_20260910_165837_stage2` (2026-09-10). The combined freeze block above is authoritative; the earlier sections remain historical.

## Stage 2 formal candidate gate

| 项目 | 真实结果 | 状态 |
|---|---|---|
| Frozen environment | Balatro 11.5 / Steam build 17459173; Lovely v0.9.0; Steamodded 26.829.0; DebugPlus v1.5.3; BalatroBot v1.5.2 with documented start.lua nil guard | <span style="color:#389e0d;">PASS</span> |
| Held-out collection | 5 seeds × 4 SHOP states; 20 usable base checkpoints, Ante 2–4 | <span style="color:#389e0d;">PASS</span> |
| Intervention audit | 20 base + 20 causal + 20 control rows; all audit rows pass; causal diff is `$.money`; control engine hash unchanged | <span style="color:#389e0d;">PASS</span> |
| Reference execution | 60 action estimates computed on real base/causal checkpoints × 10 continuations (600 calls, 0 failures); 20 control rows reused only after engine equivalence | <span style="color:#389e0d;">PASS</span> |
| Pair eligibility | 4/20 pass; 16/20 excluded | <span style="color:#cf1322;">FAIL (gate)</span> |

### Candidate and intervention counts

- Candidate pairs: 20; all were retained in [`reference_summary.csv`](./run_20260910_165837_stage2/reference_summary.csv), including exclusions.
- Intervention families: 18 `money_threshold_joker`, 2 `money_threshold_other_card`.
- Exclusions: 10 because the reference best action did not flip; 6 because base or causal bootstrap 95% CIs overlapped.
- The four passing pairs had a confident base/causal action flip under the unchanged protocol. No pair was promoted to a frozen main set because the required threshold is at least 12.

失败归因：state selection `0`（20/20 可用）；intervention validity `0`（60/60 audit pass）；reference uncertainty `6`（CI overlap）；action-value gap/design `10`（reference best action unchanged）。

### Interpretation boundary

The rollout reference ran from real `.jkr` checkpoints and produced no continuation errors, so the execution chain is usable. The 10-continuation budget is a rapid pilot budget, not evidence that every estimate is final-precision. The weak frozen continuation policy and targeted two-action shop action set yielded only 4/20 eligible pairs; this is a pair-design/reference-separation result, not an LLM capability result. No API model, Qwen model, full-game run, H1, H2, or H3 estimate was run.

## Current decision

`REVISE_PAIR_DESIGN`

The formal Stage 2 collection is complete, but the ≥12 stable, interpretable causal-pair gate was not met. The dominant issue is action-value behavior under the current money-threshold design (10 no-flip cases), followed by reference uncertainty (6 CI-overlap cases). Do not start Agent evaluation until the pair design is revised under a new run/freeze and re-screened.

Evidence: [`RUN_MANIFEST.md`](./run_20260910_165837_stage2/RUN_MANIFEST.md), [`checkpoint_manifest.csv`](./run_20260910_165837_stage2/checkpoint_manifest.csv), [`intervention_audit.csv`](./run_20260910_165837_stage2/intervention_audit.csv), [`reference_values.jsonl`](./run_20260910_165837_stage2/reference_values.jsonl), and [`reference_summary.csv`](./run_20260910_165837_stage2/reference_summary.csv).

## Next minimal action

Review the 20 pair rows and revise only the intervention/state-selection design (do not expand the sample or run models yet). A new design must keep the protocol value definition and CI/inclusion rules unchanged, then be assigned a new environment/run lock if any runtime component changes.

> Historical runtime run: `PILOT01-RUNTIME-20260910-133935` (2026-09-10). The Stage 2 section above is authoritative for the current decision.

## H3 supplemental diagnostic validation — 2026-09-15

### What was done

- Kept the 12-pair Main Pilot frozen and untouched.
- Audited the four proposed intervention families against the installed BalatroBot
  API and retained the real-RPC evidence in
  `supplemental_diagnostic_v1/runtime_audit_20260913.json`.
- Attempted live `rpc.discover`; the endpoint did not become healthy. The installed
  OpenRPC spec was audited provisionally and shows that `add` accepts Joker
  `edition`, `eternal`, `perishable`, and `rental`, reopening property branch
  construction as a possible—but not yet validated—family.
- Wrote the pre-results construct map, expanded two-stage supplemental protocol,
  decision-stage revision (`SUPPLEMENTAL_CONSTRUCT_MAP_V2.md`), machine-readable
  intervention audit, candidate registry, and targeted-ablation leakage audit.
- Patched only the runtime launcher so uvx uses the project-local tool cache; this
  does not alter prompt, state schema, scorer, reference, or inclusion rules.
- Re-ran the repository regression suite: 27 tests passed.

### Real result and gate status

| Item | Result | Gate |
|---|---|---|
| Money/economic engine setter | Live `money` 7→8 observed in prior real-RPC audit | Feasible, but no Stage-B supplemental pair yet |
| Hands/discards engine setter | Live counters changed and hashes changed | Feasible at setter level; downstream persistence pending |
| Joker slot pressure | No direct setter; buy/sell has money/Joker/inventory collateral | `NOT_CONFIRMATORY_READY` |
| Joker property | Installed `add` schema supports properties, but no live branch/purity audit yet | Provisional; not engine-validated |
| Stage-A/Stage-B supplemental pairs | 0 Stage-B-confirmed pairs | Gate not met |
| Ablation cleanliness | Main prompt/input redundantly leaks economy through prices and legal actions | `TARGETED_ABLATION_NOT_CLEAN` |
| Hands/discards leakage | Positive-vs-positive values can preserve action set, but history/effect cues require case audit | Not yet clean |
| RPC at this run | Repeated 30-second health checks failed after prior successful audits | Supplemental collection blocked |

No fixture, mock checkpoint, or JSON-only intervention was promoted. No supplemental
model or ablation run was executed. The main H1/H2/H3 results are unchanged.

### Current decision

`REVISE_SUPPLEMENTAL_DESIGN`

The construct map and leakage audit are complete, but the required live replay and
independent Stage-B reference confirmation have not been completed. The next minimal
action is to restore the already-installed BalatroBot RPC, verify a hands/discards
counter survives save/load and a gameplay transition, then collect Stage-A candidates
and confirm them with fresh Stage-B continuations. Do not start supplemental models
until the new dataset checksum and reference manifest are frozen.

## Historical runtime gate status

| Gate | Real result | Status |
|---|---|---|
| Runtime / RPC | Balatro PID 6996 running; port 12346 reachable; `balatro-cf rpc-health` returned `{"status":"ok"}` | <span style="color:#389e0d;">PASS</span> |
| 2-checkpoint dry run | 2/2 equal successor hashes after load→action→load→same action | <span style="color:#389e0d;">PASS</span> |
| G1 checkpoint fidelity | 20/20 equal successor hashes; no mismatch notes | <span style="color:#389e0d;">PASS</span> |
| Development intervention | 2 real SHOP pairs; 6/6 base/causal/control audit rows pass | <span style="color:#389e0d;">PASS</span> |
| Rollout reference | 6 real development cases × 2 actions × 10 continuations; 120 calls, 0 failures | <span style="color:#389e0d;">PASS</span> |

## Current evidence

- Causal money intervention changed the live engine value from 7 to 8; normalized diff is exactly `$.money`.
- Control intervention reused the base checkpoint and reversed only observation mapping order; engine hash remained equal to base and canonical observation hash was unchanged.
- Base/control reference action ordering matched in both development pairs. The existing weak continuation policy produced non-degenerate 10-sample confidence intervals and no recorded continuation failures.
- No API model, local model, full-game run, H1, H2, or H3 estimate was run.

Evidence files: [run manifest](./run_20260910_runtime_133935/RUN_MANIFEST.md), [G1 CSV](./run_20260910_runtime_133935/fidelity/fidelity_results.csv), [intervention audit](./run_20260910_runtime_133935/development_retry/intervention_audit_dev.csv), and [reference audit](./run_20260910_runtime_133935/development_retry/REFERENCE_AUDIT.md).

## Current decision

`READY_FOR_STAGE_2` for the next protocol step: collect the held-out seeds and candidate base checkpoints. This decision is limited to runtime, replay, intervention, and reference executability; it is not a claim about agent ranking or benchmark validity.

## Next minimal action

Freeze the current installation and run the original Stage 2 collection protocol. Keep the two development pairs marked `split=dev` and outside the frozen main set.

## Material Passport

| 字段 | 记录 |
|---|---|
| Report ID | `BCF-P01-GATE-20260909-185113` |
| 对应运行 | [`PILOT01-RUNTIME-20260909-185113`](./run_20260909_runtime_185113/RUN_MANIFEST.md) |
| 当前 Gate | G1：checkpoint fidelity |
| 状态 | <span style="color:#cf1322;">BLOCKED：未进入 fidelity</span> |
| 结论范围 | 只报告运行链检查；不报告模型能力或 benchmark 排名 |

## 1. 环境是否足够 deterministic，可做 counterfactual replay？

尚不能判断。Balatro executable 存在，但 Lovely、Steamodded、DebugPlus 和 BalatroBot 缺失，RPC 没有启动；因此尚未取得任何真实 `gamestate` 或 checkpoint。

## 2. 20 个候选状态中多少能形成稳定 causal pair？

0/20 已检查。未创建候选状态，也没有进入 Stage 2。

## 3. 不同 Agent 的 CF ranking 是否稳定？

未测量。没有真实 rollout reference 或 LLM 决策。

## 4. 相同预算下，CF 与少量 full-game 谁的 ranking variance 更低？

未测量。G1 尚未通过，按协议不运行 full-game。

## 5. CF 的 upfront cost 与 marginal cost 分别是多少？

未测量。当前只有运行链核查，没有 checkpoint、rollout、tokens 或 API 费用。

## 6. 不同 probe family 是否产生可解释、可重复的 failure profile？

未测量。没有真实 money、slot、joker property 或 hands/discards 状态。

## 7. 结论与下一步

结论：`HOLD_FOR_RUNTIME`，不是 `GO / REVISE / STOP`。阻断来自人工安装和启动条件，不能解释为研究假设失败。

下一步最小动作：完成 [BalatroBot 安装链](https://coder.github.io/balatrobot/latest/installation/)，启动服务并使 `balatro-cf rpc-health` 返回成功；随后只执行 20 个 fidelity checkpoint 的 load→action→restore→action 比较。G1 未达到 20/20 前不采集正式 case、不运行模型。

## Gate 记录

| Gate | 结果 | 说明 |
|---|---|---|
| G0 | <span style="color:#389e0d;">PASS（此前已完成，本轮未重跑）</span> | 24 tests、sample validation、81 次离线 smoke 已有日志 |
| Runtime check | <span style="color:#cf1322;">BLOCKED</span> | BalatroBot 运行链缺失 |
| G1 fidelity | `NOT_STARTED` | 0/20 attempted；没有 fidelity 结果文件 |
| Stage 2+ | `NOT_STARTED` | 按停止规则保持不变 |

## 运行链复核追加（Run ID：`PILOT01-RUNTIME-20260909-190820`）

本次重新检查确认 Balatro 本体仍存在，但 Lovely、Steamodded、DebugPlus、BalatroBot 均缺失；RPC 12346 未监听，`balatro-cf rpc-health` 返回 Windows `10061`。尝试从官方 GitHub API 获取 BalatroBot release 时，直连同样被拒绝，没有下载或写入游戏目录。

因此没有进入 Step 2，G1 仍为 `NOT_STARTED`，也没有产生 fidelity 结果文件。下一步只需人工完成 [Lovely](https://github.com/ethangreen-dev/lovely-injector)、[Steamodded Windows 安装](https://docs.smods.dev/)以及 [BalatroBot 安装](https://coder.github.io/balatrobot/latest/installation/)，启动服务后让 `balatro-cf rpc-health` 返回成功。
# 2026-09-12 Protocol-freeze audit — PROTOCOL_FROZEN

- 审计：`PRE_EVAL_AUDIT.md`；12 pairs/36 cases、8 seeds，哈希、legal actions、reference ordering 与 control 语义均通过。
- Prompt 仅含 observation 与 legal_actions，无 reference/variant/intervention 泄漏；所有系统共享同一 prompt/action schema。
- H3 主集 family 完全为 `money_threshold_joker`（12/12），因此 H3 只能作为 exploratory；另设独立 supplemental diagnostic，覆盖 `money_threshold_other_card`、`money_threshold_consumable` 及后续可验证 family，不改主集。
- 已锁定 `MODEL_MANIFEST.md`；random/greedy/reference sanity、Qwen3-8B/14B（本地）及 gpt-5/gpt-5-mini（API），repeats=3、temperature=0。
- 已通过 `PROTOCOL_AMENDMENT.md` 将 full-game 比较冻结为 20 个固定 held-out seeds/system；CF/ordinary set 与 scoring 不变。
- 冻结指纹见 `PROTOCOL_FROZEN.md`。状态：`PROTOCOL_FROZEN`；尚未运行任何正式模型结果。
- 冻结后已运行确定性 CF sanity baselines（random/greedy/reference，各 36 cases × 3 repeats），原始 JSONL 位于 `run_20260912_protocol_frozen_cf_offline/`；这些不是 API/Qwen 排名结果。

## 2026-09-12 Formal Agent Evaluation status

- Freeze re-check：dataset/prompt/protocol/scoring hashes 与冻结记录一致；`环境版本.txt` 存在于项目根目录。
- CF raw runs：random、greedy_economy、rollout_reference 均完成（36 cases × 3 repeats），见 `runs/formal_cf_*.jsonl`；汇总见 `analysis/balatro_cf_agents.csv`。
- Ordinary checkpoint raw runs：使用完全相同的 12 个 frozen base checkpoints/reference，见 `runs/ordinary_checkpoint_*.jsonl`。
- API blocker：`OPENAI_API_KEY` 未配置，OpenAI endpoint 当前不可达；未生成占位结果。
- Qwen blocker：本地 `127.0.0.1:8000/v1/models` 未监听，`LOCAL_LLM_API_KEY` 未配置；未生成占位结果。
- Full-game blocker：仓库没有可执行的 full-game runner；20 fixed seeds 未被伪造执行。
- 因此 H1/H2/H3 论文性比较暂不能估计；当前确定性 baseline 仅作管线与 ceiling sanity，不支持模型排名结论。
- 当前结论：`REVISE`（补齐真实模型 endpoint 与 full-game runner 后，沿用冻结协议继续）。

## 2026-09-13 Local-model and full-game completion

## 2026-09-13 CF versus baseline analysis

- 已生成 `CF_VS_BASELINE_REPORT.md`：full-game primary win outcome 为 0/20（全系统），标记为 floor-censored；ordinary checkpoint 四系统均 regret=0，无法区分；CF 将 random 与 greedy/Qwen/reference 分开，并额外提供 causal flip、Reliability@3 与 pair-specific failure profile。
- 结论标签：`CF_SPECIFIC_SIGNAL`（有限的诊断型证据；不等同于长期 full-game 预测优势）。
- 已生成 3 个冻结 pair case study 与 `case_studies/watch_replay_log.md`。replay 仅审计既有冻结轨迹，不进入正式统计。
- RTX 4070 12GB 当前约 8.95GB free VRAM；推荐 Qwen2.5-7B-Instruct Q4_K_M（Ollama `qwen2.5:7b`，约 4.7GB）作为下一模型。拉取在 95% 处因网络速度骤降中止，未运行 smoke，未改变 protocol。

## 2026-09-13 model gradient and supplemental diagnostic

- Qwen2.5-7B (`qwen2.5:7b`, Q4_K_M, context 8192, Ollama 0.34.0) subsequently completed download and passed 9 structured-action dev records. The earlier interrupted-pull note above is historical; no benchmark files were changed.
- Formal CF: 108/108, regret 0.0556, causal flip 0.8333, invariance error 0, Reliability@3 0.9444. Ordinary: 36/36, regret 0, Reliability@3 1.0. Full-game: 20/20 fixed seeds terminal, 0/20 wins, no errors.
- This supplies a small real-LLM CF gradient against Qwen3-4B, while ordinary remains ceiling and full-game remains floor-censored. H3 main set remains exploratory because all 12 pairs are money-threshold Joker interventions.
- Overall evidence label for this extension: `CF_SIGNAL_WITH_CEILING`.
- Regression verification after model/dependency work: `pytest -q benchmark/tests` = 27 passed. An incomplete Mistral download fragment was removed; no benchmark artifact was touched.
- Supplemental protocol/audit and prompt-ablation plan are in `SUPPLEMENTAL_DIAGNOSTIC_PROTOCOL.md`, `SUPPLEMENTAL_INTERVENTION_AUDIT.md`, and `ABLATION_PLAN.md`; no supplemental results are mixed into the main benchmark.

- Local model：Ollama 0.34.0 + `qwen3:4b-nothink`（Q4_K_M，GPU offload，context 8192）已部署；`LOCAL_MODEL_DEPLOYMENT.md` 记录 digest、Modelfile 与 endpoint。API models 标记 `EXTERNAL_API_NOT_INCLUDED_YET`。
- Formal CF：Qwen3 4B 完成 108/108（36 cases × 3 repeats），0 parse/illegal errors；raw=`runs/local_model_cf_qwen3_4b_nothink_20260913.jsonl`。
- Ordinary checkpoint：random/greedy/reference/Qwen 均完成（12 base × 3 repeats/system），raw 位于 `runs/ordinary_checkpoint_*.jsonl`。
- Full-game：薄 runner 与官方 API audit 完成；random、greedy、Qwen 各完成相同 20 fixed seeds，60/60 到 `GAME_OVER`，无 RPC/parse errors。所有三系统均为 loss；最新带 provenance 的平均 environment steps：random 9.20、greedy 5.60、Qwen 7.30。
- Exploratory outputs：`analysis/metrics_by_system.csv`、`exploratory_rank_stability.csv`、`bootstrap_rank_stability.csv`（1000 次 seed-cluster resampling）、`exploratory_cost_summary.csv`、`predictive_validity.csv`，图位于 `figures/`。
- 解释边界：ordinary base 几乎都是单一 `next_round` 动作，导致 regret 退化为 0；CF 主集单一 intervention family；full-game 三系统无胜局。因此 H1/H2 只能作 pipeline-level exploratory，不能作稳健跨模型结论；H3 MAIN SET 仍 exploratory。
- measurement/protocol：未发现需要解冻的问题。Qwen no-think 是本地 serving template deviation，冻结 prompt/schema/scoring 未改变；已记录在 deployment/changelog。
- 回归验证：`pytest -q benchmark/tests` = 27 passed。
- 当前状态：`READY_FOR_EXPLORATORY_H1_H2`（仅内部 pilot 级；API 结果仍等待 credential）。

## 2026-09-12 Qwen/full-game continuation

- Hardware probe：RTX 4070 12GB；系统可用内存约 2.6GB；磁盘 D 余量约 293GB。
- Ollama、LM Studio、vLLM 均未安装；已尝试官方 `winget install Ollama.Ollama`，下载阶段未完成，`ollama` 命令仍不可用。未下载或伪造模型。
- 本地 Qwen CF：未运行，endpoint 不存在。
- Full-game runner：仓库仅有 decision-level RPC/agent loop，没有新局初始化、terminal 判定和完整动作循环接口；未实现未经验证的第二套语义，未执行 smoke/full-game。
- API：`OPENAI_API_KEY` 缺失且 endpoint 不可达。
- 本轮未修改 frozen cases、prompt、reference、scoring 或 protocol。
