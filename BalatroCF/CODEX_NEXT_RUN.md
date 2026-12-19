# CODEX_NEXT_RUN — WAITING_FOR_AUTHORIZATION (Stage A.6 complete; Stage B0-R proposed)

**Status:** `WAITING_FOR_AUTHORIZATION`
**Updated:** 2026-12-11
**Archived previous entry:** [CODEX_NEXT_RUN_A6_COMPLETE_20261201.md](notes/archive/prompts/CODEX_NEXT_RUN_A6_COMPLETE_20261201.md)

---

## Current state

1. **Stage A.6 is complete and archived** under `outputs/run_20261201_stage_a6_01/` using the frozen `BCF-A5-EVAL-v1.0` protocol (6 fixed Seed × rule-policy traces; 5 natural losses, 1 G2 trace budget-censored at 80 actions; 167 state records, 117 effective decision records, 113 unique effective decision semantic states, 159 unique full semantic states/observations; 18/18 restore checks mapping to 10 unique candidate roots; 4 new restricted-scope QUALIFIED probes; 539.792 s total / 372 RPC / 0 RPC error). Historical A.5 remains separate (3 prior QUALIFIED, 12 PARTIAL).
2. **Research plan realigned to `CAEV-0.1` (`PROPOSED / NOT VALIDATED`)**: see [EXPERIMENT_PLAN.md](EXPERIMENT_PLAN.md). Original `EGCPD-1.1` is archived at [EXPERIMENT_PLAN_EGCPD-1.1_20261008.md](notes/archive/protocols/EXPERIMENT_PLAN_EGCPD-1.1_20261008.md).
3. **Next proposed experiment is Stage B0-R (offline contrast-aware feasibility)**: detailed draft protocol saved at [试验方案/B0R_CONTRAST_EVALUATION.md](试验方案/B0R_CONTRAST_EVALUATION.md). No B0/B0-R run has been executed in this repository snapshot.
4. **Historical Stage B draft** (`outputs/run_20261201_stage_a6_01/stage_b_proposed_protocol.md`) remains read-only and superseded by the B0-R scientific gate; do not launch it.

---

## Stop boundary (active now)

**Stop here. Do not launch Stage B0-R, Stage B, new Balatro seeds, LLM/API calls, GPU training, or live game runs until the user explicitly authorizes execution.**

When the user explicitly authorizes **Stage B0-R**, replace this entry with the authorized B0-R execution block and follow [试验方案/B0R_CONTRAST_EVALUATION.md](试验方案/B0R_CONTRAST_EVALUATION.md):
- First verify whether any local un-synced B0/B0-R results already exist; reuse verified artifacts rather than rerunning.
- Scope: protocol freeze, E1 short-vs-long ranking mismatch, E2 paired full MC vs optimized two-stage audit vs multi-stage continuation at matched budgets on the exact three-stage R0/R1 simulator, theoretical decomposition verification, and public trajectory accessibility check.
- Hard budget (once authorized): 4 hours total wall-clock (including up to 60 min literature check), `0` live Balatro runs, `0` new real game seeds, `0` paid LLM/API calls, `0` GPU training.
- Output directory: new `outputs/run_<timestamp>_stage_b0r_01/`; end with explicit `GO / CONDITIONAL_GO / NO_GO` and return `CODEX_NEXT_RUN.md` to `WAITING_FOR_AUTHORIZATION`. Do not auto-start B1/B2/C.

---

## Frozen boundaries (always enforced)

- Do not modify historical runs in `outputs/`, `benchmark/outputs/pilot_01/`, `configs/egcpd/protocol_lock.json`, or `BCF-A5-EVAL-v1.0`.
- Do not treat the restricted A.5/A.6 action surface as the full Balatro action space.
- Keep budget-censored traces distinct from natural losses; keep statistical units separate (records vs unique decision states vs unique restorable roots vs independent tasks vs independent policy families).
- No automatic `git push`, `merge`, deletion of historical artifacts, or repository visibility changes without explicit user instruction.
