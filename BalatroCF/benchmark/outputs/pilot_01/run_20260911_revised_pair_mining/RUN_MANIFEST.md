# Balatro-CF revised pair mining run manifest

- Run ID: `run_20260911_revised_pair_mining`
- Protocol: `BCF-PROTOCOL-001`; environment freeze: `PILOT01-STAGE2-20260910-170517`
- Scope: 25 newly mined real SHOP candidates, revised intervention families, screening plus independent 20-continuation reference confirmation
- Seeds: `CFSTAGE2R01`–`CFSTAGE2R05`; schedule: three Ante-2, one Ante-3, one Ante-4 shop per seed
- Models: none; no API/Qwen ranking and no H1/H2/H3 analysis
- Frozen file SHA256: `8ed3671d20cb515acae07d6084931d7ed4c5d08d9586019d7fc679c37515c5ca`
- Counts: `{"base_checkpoints": 22, "candidate_pairs": 22, "eligible_pairs": 4, "failed_pairs": 18, "intervention_families": {"money_threshold_joker": 18, "money_threshold_consumable": 4}, "exclusion_reasons": {"screening no causal preference change or CI overlap": 18}, "screening_continuations": 5, "final_continuations": 20, "reference_final_pairs": 4}`

The helper used `set(chips=100000)` only to clear blinds while reaching real shop states; the captured SHOP checkpoints retain engine-generated inventory and state. Causal variants use only `set(money=cost)` versus base `set(money=cost-1)`. Control variants reuse the base checkpoint and reverse observation mapping order only. Consumable candidates are retained as evidence; the frozen continuation policy does not use newly purchased consumables, so these may be rejected by the existing action-value gate.
