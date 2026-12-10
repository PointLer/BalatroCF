# R0 measurement audit

- R0 run: `D:\D_Desktop\CDC23重投\llm_agent_eval_study\outputs\egcpd\r0\run_20261009_r0_v3`
- R0 report root path exists: `False`; manifest-resolved report: `D:\D_Desktop\CDC23重投\llm_agent_eval_study\outputs\egcpd\r0\run_20261009_r0_v3\R0_REPORT.md`
- required artifact missing: `[]`
- raw candidate rows: `960`; selected panel rows: `1400`; raw policy-state rows: `28116`

## Findings
- Ordinary panels use one base state per selected parent; CF panels use both state IDs. The 12/24 budgets therefore expose 12/24 ordinary parents versus 6/12 CF parents.
- CF selection records the two branch IDs but the R0 feature is the mean of branch qualities. No action-probability change feature is present in the R0 panel/prediction artifacts.
- Occupancy and stage/kappa/beta coverage were reconstructed from the exact R0 evaluator for audit only. They were not fed back into R0 or R1 selectors.
- Group Y variation is reported below; the five leave-one-group-out folds are not five independent model families.

## Y by conservative group

| group | rows | Y min | Y max | Y mean |
|---|---:|---:|---:|---:|
| combo | 60 | 0.169287 | 0.447388 | 0.326897 |
| mixed | 60 | 0.108878 | 0.393260 | 0.246862 |
| planner | 120 | 0.168879 | 0.466239 | 0.336709 |
| ratio | 60 | 0.143006 | 0.447388 | 0.309080 |
| reserve | 60 | 0.142433 | 0.447388 | 0.295942 |

## Audit status

`R0_MEASUREMENT_AUDIT_COMPLETE`; coverage tables are saved separately. Cross-process candidate reconstruction did **not** match all raw parent IDs (`R0_RECONSTRUCTION_CHECK.csv`); this is retained as a reproducibility finding, not repaired in R0. The audit is diagnostic and does not alter R0 scores.
