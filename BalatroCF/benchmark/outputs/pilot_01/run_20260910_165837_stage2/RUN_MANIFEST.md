# Balatro-CF Pilot-01 Stage 2 run manifest

- Run ID: `run_20260910_165837_stage2`
- Execution date: 2026-09-10 (Asia/Shanghai)
- Environment lock: [`环境版本.txt`](./环境版本.txt), freeze ID `PILOT01-STAGE2-20260910-170517`
- Protocol: `BCF-PROTOCOL-001`; no metric, rollout, CI, or inclusion-rule changes
- Collector script SHA256: `04B29F93FFF9E9215A2143DEEF24FEB58DE0772E76546046DE3EFCFA310D3EB3`
- Scope: real checkpoint collection, money-threshold counterfactual pairs, and reference screening only
- Models: none; no API, Qwen, full-game, H1/H2/H3 runs

## Runtime command and provenance

The local service was restarted after a reproducible BalatroBot v1.5.2 start-endpoint failure (`G.GAME.viewed_back` was nil). The original file was backed up before applying a one-line nil guard. The exact successful command was:

```powershell
$env:UV_CACHE_DIR = (Resolve-Path 'benchmark\.cache').Path
uvx --offline --python benchmark\.cache\python\cpython-3.13.3-windows-x86_64-none\python.exe balatrobot serve --headless --fast --love-path 'E:\Software\Steam\steamapps\common\Balatro\Balatro.exe' --lovely-path 'E:\Software\Steam\steamapps\common\Balatro\version.dll'
```

The service reported Balatro PID `30324`; `balatro-cf rpc-health` returned `{"status":"ok"}`. Runtime versions and hashes, including the patched `start.lua`, are in the environment lock.

## Collection

- Seeds: `CFSTAGE2H01`–`CFSTAGE2H05` (five held-out test seeds)
- Target: four SHOP checkpoints per seed, two at Ante 2 and one each at Antes 3 and 4
- Result: 20 usable base checkpoints and 20 candidate pairs
- Intervention: real engine `set(money=cost-1)` for base and `set(money=cost)` for causal; one changed field (`$.money`)
- Control: same base checkpoint and engine state, reversed observation mapping order only
- Intervention audit: 60/60 pass (20 base, 20 causal, 20 control); controls pass when their unchanged engine semantics are verified
- Card family counts: 18 `money_threshold_joker`, 2 `money_threshold_other_card`
- Development cases from the prior runtime run were not mixed into this test split.

## Reference configuration

- Backend: repository `BalatroBotRolloutBackend`
- Continuation: repository `FrozenRandomHandPolicy`
- Horizon: 2 blinds
- Initial budget: 10 continuations per action, common policy seeds `20260901 + rollout_index`
- Value: `0.70 * clear_two_blinds + 0.20 * clipped_terminal_chip_ratio + 0.10 * normalized_economy`
- CI: repository bootstrap mean 95% CI
- Eligibility: both base and causal confident best, and best action changes (`pair_is_primary_eligible` logic)
- Real reference budget: 60 computed action estimates (20 base + 40 causal), 10 continuations each = 600 continuation calls, 0 failures; 20 control rows reuse base estimates only after engine equivalence.
- Control reference values were reused from base only after canonical engine-state equality; this is recorded in each JSONL row.

## Outputs

- [`checkpoint_manifest.csv`](./checkpoint_manifest.csv): all 20 candidates and variant provenance
- [`intervention_audit.csv`](./intervention_audit.csv): 60 base/causal/control audit rows
- [`reference_values.jsonl`](./reference_values.jsonl): real base and causal rollout estimates plus control reuse records
- [`reference_summary.csv`](./reference_summary.csv): pair-level eligibility and exclusion reasons
- [`stage2_counts.json`](./stage2_counts.json): aggregate counts
- `checkpoints/`: 40 `.jkr` files (20 base + 20 causal; controls reuse base)
- `states/`: 60 normalized observation files

## Gate result

Four pairs passed the existing confidence and action-flip gate; 16 failed (10 no reference action flip, 6 CI overlap). State selection and intervention validity had no failures (20/20 base and 60/60 audit rows). Reference calls had 0 continuation failures, but the 10-sample pilot budget is not a claim of final reference precision. The requested threshold of 12 valid pairs was not met; status is `REVISE_PAIR_DESIGN`. No frozen benchmark file was produced and no model ranking was started.
