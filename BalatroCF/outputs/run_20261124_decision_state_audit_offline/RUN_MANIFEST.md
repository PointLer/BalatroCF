# Run Manifest — Decision-State Audit (Offline)

- Run ID: `run_20261124_decision_state_audit_offline`
- Started: 2026-11-24 12:20 UTC
- Scope: offline audit of run82/run83, plus 24 local rule-policy decisions over the eight existing Ante 1 observations.
- No game launch, RPC call, checkpoint load, new seed, LLM/API request, Fisher/OED, or predictive-validity analysis was performed.
- No source code or historical raw result was modified. Git metadata is unavailable at the project directory (`git status` reports “not a git repository”); source-file SHA-256 values below identify the inspected implementation.

## Inputs and fingerprints

| Input | SHA-256 |
|---|---|
| `outputs/run_20261124_154548_stage_a_20seed_readycheck_82/raw/full_game_results.jsonl` | `b0f55d20cc95cf34f40271961e5a1f8e55738b956ff738289aecbba4a93349ca` |
| `outputs/run_20261124_154548_stage_a_20seed_readycheck_82/data/candidate_manifest.jsonl` | `41c901b19968030e2591c1b9df91edea937815674dc4b76a2fa33ef324b8f582` |
| `outputs/run_20261124_165400_stage_a_20seed_readycheck_83/raw/full_game_results.jsonl` | `bab4f02b2ff4c4b53332237b2c59b206b6463c4e6bf6b1300b445658d808c090` |
| `outputs/run_20261124_165400_stage_a_20seed_readycheck_83/data/candidate_manifest.jsonl` | `6e47438f70dc44eeccaf487e59228beeee08df39475ee227632426e76541465e` |
| `benchmark/src/balatro_cf/full_game.py` | `f860cca260ee05f1b8092f51ecc50cb95e3b3182ebbd1f81784eafaf36d55332` |
| `benchmark/src/balatro_cf/agents.py` | `7367b71338f38b294f8b741f6bf371c74cf38744ba253974743b06b37b8086f7` |
| `benchmark/src/balatro_cf/observations.py` | `4c77ef7fc74bb86317c0714b353ae221a21a5bb708934ba8e2e6b76420d7d6b8` |
| `outputs/run_20261124_154548_stage_a_20seed_readycheck_82/scripts/stage_a_collect.py` | `468284b3e8640e7531332fb90d1316889bda7ace200aa53c62a6486fe2c8b34b` |

The archived `runtime_preflight.json` files contain the RPC discovery payloads used for the action-surface audit. They list `buy(card|voucher|pack)`, `sell(joker|consumable)`, `reroll`, `use`, and phase actions. This run did not make a fresh live RPC request; archived schemas establish advertised API operations, not per-checkpoint engine acceptance.

## Commands / method

1. Read existing manifests, saved agent observations, full-game JSONL, archived runtime preflights, and the collector/runner/agent source.
2. Matched each snapshot to the next recorded trace row using `len(trajectory_prefix)`; checked parent hash, action membership, successor hash, and errors.
3. Imported the existing deterministic-random, greedy-economy, and public-hand-greedy policies; ran each once against each of the eight saved Ante 1 observations. Random-policy seed: `20261117`; case ID: `offline:{seed}:step{trajectory_prefix_length}`.
4. No shell command wrote into the old run directories. No test suite was rerun because implementation files were not changed.

## Results boundary

The 24 local choices are action-selection smoke outputs only. They were not executed in Balatro and are not scored against a reference Q. The eight historical post-restore actions were executed in their original full games and are reported separately from the offline smoke.
