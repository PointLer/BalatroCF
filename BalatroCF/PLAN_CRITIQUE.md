# EGCPD-1.0 critical plan review

## Verdict

`CONDITIONAL_GO`: the central question is scientifically worthwhile and potentially suitable for a CCF-A full paper, but the current document is a research strategy, not yet a frozen executable protocol. Start only with S0/S1; do not start Balatro model ranking or C-PRED/C-INC yet.

## Strengths

- Separates probe discovery, relation certification, compression, and external prediction instead of treating one score as validity.
- Correctly distinguishes deterministic-conditional Balatro reference from a public-information expectation.
- Includes generation controls, query ledgers, negative candidates, held-out model/seed splits, and cost accounting.
- Reframes the contribution from a Balatro-only benchmark to an engine-grounded probe-discovery method.

## Blocking revisions before formal experiments

1. **Execution mismatch.** The root `CODEX_NEXT_RUN.md` still contains the historical D7 instruction. A new narrow S0/S1 execution instruction is required; historical D7 files must remain immutable.
2. **EGD-v0 is not implemented.** The proposal names an acquisition heuristic but no executable candidate schema, queue state, cache key, or deterministic tie-break implementation exists.
3. **Predictive success is under-specified.** Before C-PRED/C-INC, freeze the external target, primary MAE comparison, fold construction, missingness rule, and minimum effect/interval interpretation. A positive point estimate alone is not success.
4. **Balatro information condition.** Current Balatro values are deterministic conditional on a full checkpoint and continuation policy. They can certify that conditional task, not the public-information expected value. This limitation must stay in every Balatro claim.
5. **Threshold calibration.** `gamma=0.05` and the suggested candidate/batch sizes are design choices, not justified constants. S1 should treat them as pilot parameters and freeze them only before confirmation data.
6. **Generalization evidence.** Balatro plus the exact toy resource environment is not enough for broad claims. A second executable environment is needed before claiming cross-domain transfer.
7. **Training/evaluation distinction.** The current plan supports a compact evaluation set. A claim about a compact pretraining set would require a separate training intervention and downstream generalization experiment.

## Non-blocking cautions

- `Gamma` certifies a reference-action contrast, not model competence or human-optimality.
- “Same initial action set” must be checked semantically, including object identity and argument mapping; action-count equality is insufficient.
- Candidate selection must be nested inside development folds; otherwise high-information selection can bias C-PRED/C-INC.
- The proposed 24-candidate/10-batch and 60/100-parent scales are feasibility budgets, not power guarantees.

## S0/S1 acceptance gate

Proceed to Balatro only after the exact resource environment demonstrates: (i) oracle values are independently computable, (ii) RANDOM-UNIFORM and MECH/EGD acquisition share the same candidate universe and budget, (iii) relation certificates recover known strong-contrast and negative controls, and (iv) all provenance and stopping fields are written without using model responses.

