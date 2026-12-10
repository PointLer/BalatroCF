# Pilot-01 Changelog

## 2026-09-11 — runtime wrapper, revised mining and `run_20260911_freeze_stage2`

- Added the shared runtime wrapper [`runtime.py`](../../src/balatro_cf/runtime.py) and CLI entry `balatro-cf runtime --mode {experiment,watch}`. Experiment mode is headless/fast with minimal rendering; watch mode is interactive at gamespeed 1 with visible debug/logging. Agent adapters, RPC, checkpoints, action schema, protocol and scorers are shared; watch artifacts are isolated under `benchmark/outputs/watch/`.
- Ran the mode-equivalence sanity check on five existing real checkpoints and the same action trace: normalized successor hashes matched 5/5. Runtime wrapper tests passed 3/3. No fixture or Stage 0 result was used as a real result.
- Added [`PAIR_FAILURE_ANALYSIS.md`](./PAIR_FAILURE_ANALYSIS.md), recording all original 16 failures: 10 no reference-action flip and 6 confidence-interval overlaps, with action gaps, CI widths and continuation recommendations.
- Added the reproducible real-RPC helpers `benchmark/.cache/revise_pair_mining_20260911.py`, `full_revised_candidates_20260911.py`, `confirm_initial_pairs_20260911.py` and `freeze_stage2_20260911.py`; they are recorded here because they created the revised manifests/freeze and were not used to synthesize fixtures.
- Ran two new real candidate-mining runs with held-out seeds `CFSTAGE2R01`–`CFSTAGE2R10`: 22 + 25 executable candidate pairs (47 new base checkpoints). New candidate families were 38 `money_threshold_joker` and 9 `money_threshold_consumable`; the original batch remains 18 Joker and 2 other-card cases. All rejected candidates and three no-supported-target records remain in their source manifests.
- Kept protocol definitions unchanged. Screening used five continuations only to find candidates; every selected frozen pair was independently recomputed with 20 continuations under the existing `FrozenRandomHandPolicy`, two-blind horizon, value weights, bootstrap CI and action-flip gate. The original four 10-sample passes were rechecked: P005, P007 and P018 remained eligible; P009 became CI-overlap and was not frozen.
- Created [`run_20260911_freeze_stage2_v2`](./run_20260911_freeze_stage2_v2/) as the authoritative combined freeze: 67 candidate pairs, 12 eligible pairs, 36 schema-valid frozen cases (base/causal/control), 36 final reference rows with 20 continuations each and zero continuation failures. Frozen family composition is 12 Joker money-threshold pairs; consumable candidates are retained as rejected evidence because the frozen continuation does not use newly bought consumables. The v2 `frozen_cases.json` is a directly loadable JSON list; metadata is in `freeze_metadata.json`.
- Updated [`PILOT_01_REPORT.md`](./PILOT_01_REPORT.md) with Task A equivalence, revised candidate counts and the final gate. Current status is `READY_FOR_AGENT_EVAL`; no API/Qwen ranking or H1/H2/H3 analysis was run.

## 2026-09-10 — `run_20260910_165837_stage2`

- Frozen the formal Stage 2 environment in the project-level [`环境版本.txt`](../../../环境版本.txt): Balatro 11.5 / Steam build 17459173, Lovely v0.9.0, Steamodded 26.829.0, DebugPlus v1.5.3, BalatroBot v1.5.2, and `BCF-PROTOCOL-001` with locked hashes.
- Recorded and backed up a one-line BalatroBot `start.lua` compatibility guard for a reproducible `G.GAME.viewed_back` nil error. The patch only skips the optional presentation object when absent; it does not change metrics, rollout, CI, or inclusion rules.
- Added the real-RPC Stage 2 collector [`formal_stage2.py`](../../.cache/run_20260910_165837_stage2/formal_stage2.py). It collected five held-out seeds and 20 real SHOP base checkpoints, constructed 20 money-threshold causal pairs and representation-only controls, and preserved all candidate rows and provenance.
- Generated 60 real base/causal action estimates with 10 continuations per action (600 continuation calls, no failures); 20 control reference rows were reused only after canonical engine-state equality and are explicitly marked in `reference_values.jsonl`.
- Results: 4/20 pairs passed the unchanged reference confidence/action-flip gate; 16/20 failed (10 no action flip, 6 CI overlap). Intervention audit was 60/60 rows pass (20 base, 20 causal, 20 control).
- Because the required threshold is ≥12 valid pairs, no `frozen_cases.json` was created. Current status is `REVISE_PAIR_DESIGN`; no API, Qwen, full-game, H1, H2, or H3 ranking was run.
- No protocol or package source files were changed. All new result files are under [`run_20260910_165837_stage2`](./run_20260910_165837_stage2/).
- After execution, the collector output root was corrected to the canonical `benchmark/outputs/pilot_01` run directory; the copied files there are the authoritative artifacts.
- Corrected the audit export semantics so an expected representation-only control (`intervention_applied_to_engine=False` plus unchanged engine hash) is counted as a passing audit row; this changed no experiment result or protocol rule. Final audit is 60/60 pass.
- Corrected checkpoint paths in the authoritative manifest and reference JSONL to the canonical run directory and added run/protocol IDs, state paths, checkpoint hashes, and observation hashes; all referenced checkpoint files now resolve locally.
- Added run ID, protocol version, and environment freeze ID to the intervention and reference summary CSVs for cross-file provenance.
- Added reference stability fields to `stage2_counts.json`: 60 computed estimates plus 20 control reuses, 600 continuation calls, 0 failures, mean CI width 0.0113, maximum CI width 0.0391, and the two exclusion-reason counts.
- Normalized `checkpoint_manifest.csv` variant `case_id` values to the explicit base/causal/control IDs; the collector template was updated likewise.
- Ran a read-only cross-file consistency check: 20 summaries, 60 audit rows (all pass), 60 reference JSONL rows (0 continuation failures), and exactly 4 eligible pairs; no frozen file exists as required by the failed gate.

## 2026-09-09 — `PILOT01-RUNTIME-20260909-185113`

- 没有修改任何实验代码、metric、reference definition 或 inclusion threshold。
- 新增 runtime-check manifest 与 Gate 报告。
- 未创建或覆盖 checkpoint、fidelity CSV、reference values、模型 runs 或 full-game outputs。

## 2026-09-09 — `PILOT01-RUNTIME-20260909-190820`

- 重新核查真实运行链；没有修改实验代码、metric、reference definition 或 inclusion threshold。
- 尝试从官方 GitHub API 获取 BalatroBot release，因网络连接被拒绝而停止；没有下载或写入游戏目录。
- 新增运行记录：`run_20260909_runtime_190820/RUN_MANIFEST.md`。
- G1 仍为 `NOT_STARTED`；未创建 dry-run 或 fidelity 输出。

## 2026-09-10 — `PILOT01-RUNTIME-20260910-133935`

- 按用户授权从官方来源下载并安装 Lovely Injector v0.9.0、Steamodded stable `26.829.0`、DebugPlus v1.5.3 和 BalatroBot v1.5.2；安装路径、来源 URL、SHA256、commit 和命令完整记录在 [`RUN_MANIFEST.md`](./run_20260910_runtime_133935/RUN_MANIFEST.md)。
- 由于实际 Balatro 安装在 `E:`，BalatroBot 使用 `--love-path` 与 `--lovely-path` 启动；RPC 12346 健康检查通过。
- 新增本次运行的真实执行辅助脚本：`benchmark/.cache/run_20260910_runtime_133935/real_fidelity.py` 与 `dev_audit.py`。脚本只调用真实 BalatroBot JSON-RPC，不生成 fixture 或伪 checkpoint。
- `real_fidelity.py` 首次 dry run 2/2 PASS；正式 G1 20/20 PASS。每行保存实际 `.jkr` checkpoint、规范化状态和 successor hash。
- `dev_audit.py` 完成 2 个 development-only money pairs（base/causal/control）：6/6 audit rows PASS；causal 使引擎 money 从 7 变为 8，control 保持引擎 hash 不变。
- 真实 rollout reference 完成 6 cases × 2 actions × 10 continuations，共 120 次 continuation，0 次失败；结果在 `development_retry/REFERENCE_AUDIT.md`。
- 第一次 development audit 因 CSV field list 缺少 `seed` 中止，未覆盖任何输出；修正后写入新的 `development_retry` 目录。未修改 metric、reference definition、horizon、continuation policy 或 inclusion threshold。
- 更新 [`PILOT_01_REPORT.md`](./PILOT_01_REPORT.md) 与 [`FIDELITY_REPORT.md`](./FIDELITY_REPORT.md)；当前状态为 `READY_FOR_STAGE_2`。没有运行正式 API 模型、Qwen、本地模型 ranking、full-game、H1/H2/H3。
# 2026-09-12 — protocol-freeze audit

- Added `PRE_EVAL_AUDIT.md`, `PROTOCOL_FROZEN.md`, `MODEL_MANIFEST.md`, and `PROTOCOL_AMENDMENT.md`.
- Audited all 12 frozen pairs: hashes, legal actions, reference ordering/gaps, control semantics, seed/family coverage, and prompt leakage. No validity blocker found.
- Frozen dataset SHA-256: `1959da877763ee1c22bff3f7d2832633275d7ee384c7282fc2c23596f833321d`; prompt bundle SHA-256: `8fe3db0f4bec3281ff2a0c86c34f952ed4d39d134aac0c7a331a8b68f0bf4975`.
- H3 main set is exploratory due to 12/12 `money_threshold_joker`; supplemental diagnostic is independent and will not alter frozen H1/H2 cases.
- Full-game comparison amended and frozen at 20 held-out seeds/system before model results.
- After freeze, ran only deterministic CF raw baselines (random/greedy/reference, 36 cases × 3 repeats) under `run_20260912_protocol_frozen_cf_offline/`; no API/Qwen calls or ranking were performed.
- Formal evaluation pass: repeated freeze checksum verification; wrote `runs/formal_cf_*.jsonl` and same-checkpoint ordinary base-only runs. API and local Qwen endpoints were unavailable, and no full-game runner exists in the repository, so no fabricated model/full-game data or H1/H2/H3 claims were produced.
- Attempted authorized Ollama deployment via official Winget (`Ollama.Ollama` 0.34.0); download did not complete and executable is unavailable. Hardware: RTX 4070 12GB, ~2.6GB available RAM. Full-game implementation was not fabricated because required new-game/terminal RPC semantics are absent.
- 2026-09-13: Ollama 0.34.0 + official Qwen3 4B layer deployed; created archived `qwen3:4b-nothink` Modelfile (Q4_K_M, context 8192, temperature 0/top_p 1/top_k 20). Qwen3 completed formal CF 108/108 and ordinary 36/36 with zero parse/illegal errors.
- 2026-09-13: Added `full_game.py` and `full-game` CLI using documented `menu/start/select/play/discard/cash_out/shop/next_round/GAME_OVER` API. Random, greedy and Qwen each completed the same 20 fixed seeds; 60/60 terminal records are present. Added exploratory metrics, cost summaries and figures; no API credentials were used.
- 2026-09-13: Added full-game provenance fields (prompt/action-schema versions and adapter metadata) and reran all 20-seed systems under `formal_*_20260913_v2.jsonl`; 60/60 terminal, zero errors. `RUN_MANIFEST.md` records exact run files and model/runtime fingerprints.
- Regression check after runner/adapter changes: `pytest -q benchmark/tests` = 27 passed.
- Added thin `full_game.py` runner and CLI `full-game`, reusing existing agent adapters, prompt, action schema and RPC. Official API audit recorded in `FULL_GAME_INTERFACE_AUDIT.md`.
- Qwen/Ollama adapter sends `think=false` only to the Ollama endpoint: this disables the separate reasoning channel for action-only JSON output without changing the frozen prompt/schema; it is recorded as a local-runtime setting.
- Built local Ollama model `qwen3:4b-nothink` from the official Qwen3 layer with a ChatML template that does not open a reasoning block. This preserves the frozen user prompt and action schema while making JSON-only serving tractable; exact Modelfile is archived beside the deployment record.
## 2026-09-13 CF-vs-baseline analysis

- Added `CF_VS_BASELINE_REPORT.md` and three frozen-pair case studies under `case_studies/`.
- Marked full-game primary outcome floor-censored (all 60 runs loss); no replacement metric used.
- Recorded exploratory watch replay audit (no new formal data). Main conclusion: `CF_SPECIFIC_SIGNAL` with limited diagnostic scope.
- Hardware/model follow-up: RTX 4070 12GB; attempted official Ollama pull of `qwen2.5:7b` (~4.7GB Q4_K_M), interrupted at 95% after sustained network slowdown; no benchmark changes.

## 2026-09-13 model gradient and supplemental design

- Qwen2.5-7B (`qwen2.5:7b`, Ollama 0.34.0, Q4_K_M, context 8192) pulled successfully and passed 9 structured-action dev records.
- Formal CF completed 108/108 and ordinary checkpoint completed 36/36; raw files are `runs/formal_cf_qwen2.5_7b_20260913.jsonl` and `runs/ordinary_checkpoint_qwen2.5_7b_20260913.jsonl`.
- Formal full-game completed all 20 fixed seeds (`full_game/formal_qwen2.5_7b_20260913.jsonl`), 0/20 wins, 180 calls/steps, no errors.
- Updated `analysis/metrics_by_system.csv` and `analysis/exploratory_cost_summary.csv` with Qwen2.5-7B rows; frozen protocol and main cases unchanged.
- Added `MODEL_GRADIENT_REPORT.md`, `SUPPLEMENTAL_DIAGNOSTIC_PROTOCOL.md`, `SUPPLEMENTAL_INTERVENTION_AUDIT.md`, and `ABLATION_PLAN.md`.
- Real engine audit confirms money and hands/discards setters; slot-pressure cases require action-induced checkpoints; joker-property JSON-only edits are excluded pending engine provenance.
- Attempted second-family Mistral-7B-Instruct pull; stopped at 27% when network slowed to ~1.6 MB/s (projected >30 minutes). No Mistral data generated and no protocol changes.
- Removed only the incomplete Mistral download fragment (~4.4GB) after the pull was stopped; C: recovered ~2.1GB free. Regression suite re-run: `pytest -q benchmark/tests` = 27 passed.

## 2026-09-15 — H3 supplemental pre-results audit

- Kept the Main Pilot frozen dataset, prompt, reference, scoring and seed list unchanged; checksum revalidated as `1959DA877763EE1C22BFF3F7D2832633275D7EE384C7282FC2C23596F833321D`.
- Added [`SUPPLEMENTAL_CONSTRUCT_MAP.md`](./SUPPLEMENTAL_CONSTRUCT_MAP.md) with pre-registered constructs, confounds, positive/negative controls, and Stage-A/Stage-B inclusion rules for money, hands/discards, Joker slot pressure and Joker property.
- Added [`SUPPLEMENTAL_CONSTRUCT_MAP_V2.md`](./SUPPLEMENTAL_CONSTRUCT_MAP_V2.md), making decision stage, direct versus derived variables, leakage, sensitivity/invariance and falsification conditions explicit.
- Added `supplemental_diagnostic_v1/rpc_discover_attempt_20260915.json`, recording that live `rpc.discover` was attempted but blocked by the same health timeout; the installed OpenRPC file is referenced by path and checksum only.
- Added [`ABLATION_AUDIT.md`](./ABLATION_AUDIT.md). The frozen input exposes affordability redundantly through `money`, prices and legal-action availability; no clean economy ablation exists in the current task. `ABLATION_PLAN.md` is now explicitly `TARGETED_ABLATION_NOT_CLEAN`; no ablated result was run.
- Expanded [`SUPPLEMENTAL_DIAGNOSTIC_PROTOCOL.md`](./SUPPLEMENTAL_DIAGNOSTIC_PROTOCOL.md) and [`SUPPLEMENTAL_INTERVENTION_AUDIT.md`](./SUPPLEMENTAL_INTERVENTION_AUDIT.md). Added machine-readable `supplemental_intervention_audit.csv` and `candidate_registry.csv`; all rows are feasibility/screening evidence, with zero final supplemental pairs.
- Real-RPC feasibility evidence remains limited to the prior disposable audit: money 7→8 and live hands/discards counters. Downstream persistence and independent Stage-B reference confirmation were not completed after RPC health became unavailable. `rpc.discover` could not be called live; the installed OpenRPC spec was audited locally and shows `add` supports Joker edition/eternal/perishable/rental, so property is provisional pending a common-parent live branch audit. Slot pressure remains `NOT_CONFIRMATORY_READY`.
- Fixed runtime launcher reproducibility by setting `UV_TOOL_DIR` inside the configured project cache (no experiment logic or protocol change). `pytest -q benchmark/tests` and `python -m compileall -q benchmark/src` pass.
- Current supplemental status: `REVISE_SUPPLEMENTAL_DESIGN`; no supplemental model, ablation, watch replay or H3 confirmatory analysis was generated.
