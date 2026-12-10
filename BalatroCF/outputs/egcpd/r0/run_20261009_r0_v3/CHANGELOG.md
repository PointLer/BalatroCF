# R0 changelog

- Frozen the R0 exact three-stage procurement environment, policy groups, panel budgets, split rule, selector formulas, ridge predictor, and label-unlock order.
- Completed 5 development batches and 20 independent confirmation batches; no LLM, API, Balatro, or controller execution was used.
- Corrected the reporting aggregation to average all leave-one-group-out folds within each batch before computing batch bootstrap comparisons. The final confirmation run is `run_20261009_r0_v3`.
- Added post-label compression-versus-external-outcome audit and leakage checks. Historical Main, supplemental, checkpoint, and Balatro raw data remained unchanged.
