# D4 Relational Audit — 12 money groups

Source: `D4_REFERENCE12_VALUES.jsonl`; model outputs were not read by the audit. Reference config: `money_ref_v2_nonshop_public_hand_v2`, horizon 2, public hand heuristic v2.0, deterministic conditional n_effective=1.

All groups have equal base/causal legal-action sets and equal control/base engine values. `best_action_set_changed=0`, `rank_order_changed=0`, `STABLE_PREFERENCE=12`. Continuous top gaps and delta gaps are in the CSV. No frozen near-tie threshold exists, so near-tie is deliberately marked `NOT_ASSESSED_NO_FROZEN_THRESHOLD`; this is not a newly invented selection rule.

The gate is `MONEY_RELATIONAL_SIGNAL_WEAK`; no expansion to 24/60 candidates was attempted.
