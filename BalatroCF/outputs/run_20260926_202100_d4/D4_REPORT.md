# D4 报告：money probe relational audit

## Material Passport

- Artifact type: experiment result / engine-reference audit
- Verification status: VERIFIED for the stated conditional reference coverage; not formal C-PRED/C-INC
- Run: `run_20260926_202100_d4`
- Execution instruction: `CODEX_NEXT_RUN.md`, SHA-256 `296e8bad2053294a23518226884267ae92d98bc85b9b7a9d891f6bd830eb62f3`
- Scientific protocol: `EXPERIMENT_PLAN.md`, snapshot SHA-256 `d7b28df32619b5186a7ee10d213973f7269a0ba7242e41ff08a3724af4c17328`

## 1. DeepSeek configuration

D3 raw requests contain 65 successful records for `deepseek-flash` through the official DeepSeek adapter. Every request sent `thinking={"type":"disabled"}`; `reasoning_effort` was not sent and no returned field establishes a low/high/max setting. Temperature was 0, max_tokens 1024, JSON response format, non-streaming. D4 did not run the optional 27-request max-sensitivity experiment and did not run any new game/model benchmark.

## 2. Reference v2 completion

- 12 money groups, 24 base/causal engine states, all 72 legal action branches.
- 18 action branches reused only after checkpoint/action/trace/hash/config verification; 54 branches executed live in this run.
- Horizon 2, `public_hand_heuristic_v2.0`, deterministic conditional, n_effective=1, CI not applicable; no duplicate trajectory was counted as an independent sample.
- 12 control rows reuse base engine values by protocol and are not independent continuations.
- 0 errors, 768 mutating RPC calls, approximately 2168.4 seconds.

## 3. Relational-information audit (engine only)

| quantity | result |
|---|---:|
| best-action-set changed | 0 / 12 |
| rank-order changed | 0 / 12 |
| stable preference | 12 / 12 |
| margin-shift-same-best | 0 / 12 |
| missing/invalid reference | 0 / 12 |
| near-tie count | not assessed: no frozen near-tie threshold |

All 12 causal branches add money but preserve the action preference and full action ranking. Value margins are retained continuously in `D4_RELATIONAL_AUDIT_12.csv`; no result-based category threshold was introduced. The small numerical shifts do not constitute relational signal for the D4 gate.

**Gate:** `MONEY_RELATIONAL_SIGNAL_WEAK`. Candidate expansion was not started. Current accepted pool remains 12 money groups from 12 seed clusters, one `money_economic` family, with no new candidates.

## 4. Model panel

Confirmed independent base-model lineages with existing executable/historical evidence: **3** — Qwen2.5, Qwen3, and DeepSeek V4.1 Flash. Qwen2.5 3B is the same lineage as Qwen2.5 7B and is dev-only; random/greedy are not model groups. Tencent/Yuanbao remains provider-unresolved; planned GPT entries have no D4 raw run. Therefore status is `MODEL_PANEL_<4`.

## 5. Readiness

`READY_FOR_FORMAL_C_PRED` is **not reached**. Reasons are independent: money relational signal is weak, candidate pool remains 12 rather than the planned expansion, and the executable independent model panel has 3 rather than >=4 groups. C-PRED/C-INC remain **未正式验证**. No frozen Main/supplemental/reference/scoring/prompt was modified.
