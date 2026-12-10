# CODEX_NEXT_RUN — Stage A.6 complete; Stage B awaits authorization

## Current status

Stage A.6 finished under run `outputs/run_20261201_stage_a6_01/` using the frozen `BCF-A5-EVAL-v1.0` protocol. The user-started Steam instance passed live RPC health, discovery (22 methods), and MENU checks. Profile 1 hashes matched the accepted baseline before and after the experiment; the active blank Profile 2 was user-confirmed, not independently decoded.

Six fixed Seed × rule-policy traces were executed: five natural losses and one G2 trace censored at the 80-environment-action cap. The run recorded 167 state records, 117 effective decisions, 159 unique full semantic states, 18/18 checkpoint restores, five executed alternate branches, and four new restricted-scope QUALIFIED probes. The inherited A.5 set remains separate (3 QUALIFIED, 12 PARTIAL). No LLM, new Seed, protocol change, or Stage B run occurred.

The live runner exited nonzero only after collection and audit, in its offline summary function (`checkpoint_rows` was undefined). Raw traces are intact; the reporting fix and offline rebuild passed. See `stage_a6_final_report.md`, `stage_a6_policy_comparison.md`, `stage_a6_cost_breakdown.csv`, and `config/execution_status.json`.

## Next step

**Stop here. Do not launch Stage B, new seeds, LLM calls, or more game runs until the user explicitly authorizes them.** The current pool supports a small engineering smoke of 1/2/4-step prefixes, but not predictive-validity claims: seeds were previously used for engineering, the strategies are deterministic/rule-based, and one longer trace was budget-censored.

If Stage B is authorized later, first revise and freeze the draft in `outputs/run_20261201_stage_a6_01/stage_b_proposed_protocol.md` to specify independent seed and Agent-family splits, the external long-horizon outcome, range/floor checks, budgets, and stopping rules. The A.6 data are development evidence only and must not be represented as held-out validation.

## Frozen boundaries

- Do not modify A.5 Main/supplemental data or `BCF-A5-EVAL-v1.0`.
- Do not treat the restricted action surface as the full Balatro action space.
- Keep censored traces missing/censored, not natural losses.
- Preserve all raw A.6 trajectories, observations, checkpoints, branch records, and RPC cost rows.
- No push/merge was performed.

## Evidence

- `outputs/run_20261201_stage_a6_01/EXECUTION_PROMPT.md`
- `outputs/run_20261201_stage_a6_01/RUN_MANIFEST.md`
- `outputs/run_20261201_stage_a6_01/CHANGELOG.md`
- `outputs/run_20261201_stage_a6_01/runtime/save_guard_before_resume_20261201_02.json`
- `outputs/run_20261201_stage_a6_01/runtime/save_guard_after_collection.json`
- `outputs/run_20261201_stage_a6_01/data/full_game_runs.jsonl`
- `outputs/run_20261201_stage_a6_01/data/a6_decisions.jsonl`
- `outputs/run_20261201_stage_a6_01/logs/rpc_cost_log.jsonl`
