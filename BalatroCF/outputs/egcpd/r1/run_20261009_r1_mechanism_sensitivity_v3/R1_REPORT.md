# R1 mechanism-strength sensitivity report

## Executive answer

R0 的 CF 输给普通随机题，首先不是因为反事实分支没有被执行，而是因为固定状态响应预算下，CF 每个 pair 消耗两个 branch：12/24-call 只覆盖 6/12 个独立 parent，而 O-RAND 覆盖 12/24 个 parent；R0 的 CF 特征又把两分支质量取均值，丢掉了分支差异。R0 audit 的 960 个候选中只有 5 个 Gamma > 0.05，候选 Gamma 均值为 0.001532，说明多数 pair 的可识别关系信号很弱。

R1 在同一三阶段环境中仅按预注册的低/高 κ 分层重跑，未调用 LLM、未运行 Balatro、未改 R0 历史。R1 共 20 个 confirmation batches、960 个新 parent、11 个 Gamma > 0.05。O-RAND 的 MAE 仍低于 CF-GAMMA-MEAN；关系特征版本更差而不是更好：ALL/12-call 的 CF-GAMMA-REL MAE=0.045873，CF-GAMMA-MEAN=0.026650；ALL/24-call 分别为 0.046587 与 0.017316。反事实分支在本协议和预算下没有带来额外预测信息。

因此本轮结论为 **R1_NO_CF_INCREMENT**。下一阶段应停止继续堆叠等预算的 CF-GAMMA/关系特征和低信息 money pair；优先修正候选覆盖/预算公平性与可复现采样，再决定是否设计真正改变动作相对价值、且有足够 Gamma 分布的关系探针。不要进入 LLM/Balatro 验证或正式 C-PRED/C-INC。

## 1. Frozen inputs and provenance

- R1 run: `run_20261009_r1_mechanism_sensitivity_v3`。
- Plan: `EXPERIMENT_PLAN.md` SHA-256 `7b7731392804563f8747091fdfa9dc8dacf0f8815832efb0d2aae2014e20e6fd`。
- R1 instruction: `CODEX_NEXT_RUN_R1.md` SHA-256 `055f14f590f25531aa0b43a124b19c15d5bdc638f17345aa32705cf920b7c367`。
- R0 implementation SHA-256 `6065c8f5e22c074bcfdba134f38c641bc4aff57c1d17490b36c1459dc7fc85f6`。
- R0 report is not present at project root. The manifest-resolved historical report used read-only is `outputs/egcpd/r0/run_20261009_r0_v3/R0_REPORT.md`。
- `model_calls=0`, `new_balatro_runs=0`。

Two early R1 run directories are retained as failed implementation attempts and are not included in results: the first used string policy IDs as objects; the second exposed a training-only response map on the test feature path. The v3 run was frozen after both fixes and passed the three R1 tests.

## 2. R0 measurement audit

The raw R0 confirmation files were read without modification: 960 candidate relations, 1,400 selected panel rows, and 28,116 policy-state response rows. The R0 candidate pool contains 960 unique parents across 20 batches; stage counts are t1=250, t2=391, t3=319; kappa counts are 0=288, 4=240, 8=288, 12=144; only 5/960 candidates have Gamma > 0.05; mean Gamma is 0.001532.

At 12/24 state-response calls, ordinary panels expose 12/24 parents while paired CF panels expose 6/12 parents. Distinct selected-parent counts in R0 are O-RAND 907, O-CRS 780, CF-RAND 743, CF-GAMMA 240, CF-CRS 530, and CF-OCC 243. The R0 feature is branch-quality mean; the original artifacts do not contain an action-probability relation feature.

The audit also found a reproducibility caveat: independently reconstructing R0's candidate pool does not reproduce all parent IDs. The reason is visible in the frozen R0 source: a `set` is iterated while assigning pseudo-random exponential keys, so Python hash iteration order can change the candidate order across processes. This is recorded in `R0_RECONSTRUCTION_CHECK.csv`; no R0 result was rewritten.

## 3. Relational-feature audit

`S_rel = 0.5 + sum_a Delta_p(a) Delta_Q(a)/(2R)` (0.5 when `R≈0`) passed common-shift invariance, unchanged-policy neutrality, and [0,1] bounds. On the R0 panels, the relational one-feature predictor had mean test MAE 0.043598; 2.25% of held-out policy/panel cases had no relational signal. The feature is therefore implemented and auditable, but its R0 signal is not predictive enough to justify replacing the mean feature.

## 4. R1 protocol execution

R1 kept stages, catalogs, transitions, reward, policy library, oracle, split, predictor, Gamma threshold, and budgets unchanged. Only kappa was stratified: LOW `{0,4}`, HIGH `{8,12}`. Confirmation used 10 LOW and 10 HIGH batches; every batch produced 48 candidates. There were 960 candidate parents total, 11 Gamma-strong candidates, 1,221 candidate attempts, 27,720 raw policy-state rows, 5,760 predictions written and fsynced before labels, and 360 outcome rows.

The dev gate completed 5/5 batches. Confirmation completed 20/20 batches. The formal outputs contain no LLM or Balatro data.

## 5. Method results

All numbers below are MAE; lower is better. Bootstrap is over batch clusters with common resampling indices.

| stratum | budget | O-RAND | O-CRS | CF-RAND-MEAN | CF-GAMMA-MEAN | CF-GAMMA-REL | CF-RAND-REL | O-MATCHED-BASE |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| LOW | 12 | 0.011044 | 0.019064 | 0.016499 | 0.017692 | 0.035380 | 0.035723 | 0.022274 |
| LOW | 24 | 0.009333 | 0.012073 | 0.011389 | 0.009580 | 0.036244 | 0.041055 | 0.011990 |
| HIGH | 12 | 0.018760 | 0.024465 | 0.024221 | 0.035609 | 0.056366 | 0.050383 | 0.036183 |
| HIGH | 24 | 0.016336 | 0.017293 | 0.019940 | 0.025053 | 0.056929 | 0.056195 | 0.022396 |
| ALL | 12 | 0.014902 | 0.021765 | 0.020360 | 0.026650 | 0.045873 | 0.043053 | 0.029229 |
| ALL | 24 | 0.012834 | 0.014683 | 0.015665 | 0.017316 | 0.046587 | 0.048625 | 0.017193 |

Paired differences are in `confirm/paired_differences.csv`. Across all 20 batches, CF-GAMMA-REL is worse than CF-GAMMA-MEAN by +0.019222 at 12 calls (95% CI [+0.013367,+0.025201]) and +0.029270 at 24 calls (CI [+0.023749,+0.034322]). CF-GAMMA-MEAN is worse than O-RAND by +0.011748 at 12 (CI [+0.006435,+0.017159]) and +0.004482 at 24 (CI [+0.000878,+0.007992]). The matched-base comparison is diagnostic and unequal in physical state calls (6/12 base states versus 12/24 paired states); its ALL differences are +0.002579 at 12 and −0.000123 at 24, both with CIs crossing zero.

## 6. Answers to the R1 questions

1. **Why did CF lose to ordinary random?** Under equal state-call budget, CF sampled half as many independent parents. R0/R1 candidate Gamma was sparse, and averaging branch qualities suppressed the already-small relation signal. The high-κ stratum increases Gamma somewhat (R1 mean Gamma 0.003911 vs 0.002068 low; 10 vs 1 strong candidates), but CF-GAMMA-MEAN still loses to O-RAND in both budgets.
2. **Did extra counterfactual branches add information?** No in this environment and protocol. The explicit relation feature was consistently worse than its mean counterpart, and CF-GAMMA-MEAN did not beat O-RAND. Matched-base results do not show a robust gain and are not an equal-cost comparison.
3. **What should stop next?** Stop investing in repeated equal-budget CF pairing with the present money transform, CF-GAMMA ranking, and `S_rel` one-feature predictor. Do not tune them against confirmation outcomes. If the project continues, first fix deterministic candidate generation and redesign/validate a higher-yield action-relative transform or a budget-fair comparison; only then consider new model or game runs.

## 7. Gate status

- R1 offline audit: **COMPLETE**, with reproducibility caveat recorded.
- R1 dev sensitivity gate: **5/5 COMPLETE**。
- R1 confirmation: **20/20 COMPLETE**。
- Leakage/label ordering: **PASS** (`no_leakage_checks.json`)。
- C-PRED/C-INC: **NOT RUN**。
- LLM/Balatro: **NOT RUN**。
- Final status: **R1_NO_CF_INCREMENT**。
