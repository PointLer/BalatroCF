# Balatro-CF Pilot-01 frozen Stage 2 manifest

- Run ID: `run_20260911_freeze_stage2_v2`
- Protocol: `BCF-PROTOCOL-001`; environment freeze: `PILOT01-STAGE2-20260910-170517`
- Scope: combined immutable manifests from the initial Stage2 run plus two revised real-candidate mining runs; no model ranking
- New real candidate pairs mined: `47`; total candidate pairs: `67`
- Frozen gate: `12` eligible pairs, `36` schema-valid cases
- Intervention family counts (all candidates): `{"money_threshold_joker": 56, "money_threshold_other_card": 2, "money_threshold_consumable": 9}`
- Intervention family counts (frozen): `{"money_threshold_joker": 12}`
- Reference: repository `FrozenRandomHandPolicy`, horizon 2 blinds, common seed 20260901, value weights and bootstrap CI unchanged; all frozen actions have 20 fresh continuation samples
- Frozen cases SHA256: `1959da877763ee1c22bff3f7d2832633275d7ee384c7282fc2c23596f833321d`
- Models: none; API/Qwen/H1/H2/H3 not run

All rejected candidates remain in `reference_summary.csv`, `checkpoint_manifest.csv`, `intervention_audit.csv` and `candidate_rejection_log.json`. The three source runs and this freeze use the same locked Balatro/Mods/BalatroBot/protocol versions.
