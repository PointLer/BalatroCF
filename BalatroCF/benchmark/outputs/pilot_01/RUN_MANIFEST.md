# Pilot-01 Run Manifest — 2026-09-13

Protocol: `BCF-PROTOCOL-001`; frozen dataset: `run_20260911_freeze_stage2_v2/frozen_cases.json`; all new artifacts use independent filenames/run ids and do not overwrite prior raw data.

## Local model

- Ollama 0.34.0; `qwen3:4b-nothink`, custom Modelfile SHA-256 `8302438c075b27626c3c5ded114c6ed936ae837337649bfd362c968c461e0b`; endpoint `http://127.0.0.1:11434/v1`; context 8192; temperature 0/top_p 1/top_k 20.
- Ollama 0.34.0; `qwen2.5:7b` (Q4_K_M, model ID `845dbda0ea48`), endpoint `http://127.0.0.1:11434/v1`, context 8192, temperature 0. Loaded sequentially with Qwen3; not concurrently resident.

## Decision-level runs

- `formal_cf_random.jsonl`, `formal_cf_greedy.jsonl`, `formal_cf_reference.jsonl`: 36 cases × 3 repeats/system.
- `local_model_cf_qwen3_4b_nothink_20260913.jsonl`: 36 × 3 = 108 live local-model records, zero errors.
- `formal_cf_qwen2.5_7b_20260913.jsonl`: 36 × 3 = 108 live local-model records, zero parse/transport errors (six scored decision-regret records).
- `ordinary_checkpoint_*.jsonl`: 12 frozen base cases × 3 repeats/system, same reference values.
- `ordinary_checkpoint_qwen2.5_7b_20260913.jsonl`: 12 × 3 = 36 live local-model records, zero errors.

## Full-game runs

- `formal_random_20260913_v2.jsonl`, `formal_greedy_20260913_v2.jsonl`, `formal_qwen3_4b_nothink_20260913_v2.jsonl`: identical 20 fixed seeds (`FG20260912-01`…`FG20260912-20`), 60 terminal records, zero RPC/parse errors.
- `formal_qwen2.5_7b_20260913.jsonl`: same 20 fixed seeds, 20/20 terminal loss outcomes, 180 calls/steps, zero errors. Smoke: `smoke_qwen2.5_7b_20260913.jsonl`, 2/2 terminal.
- Second-family attempt: official Ollama pull `mistral:7b-instruct` was stopped at 27% after throughput dropped to ~1.6 MB/s; no Mistral model or results are included.
- Smoke: random/greedy/Qwen each have independent two-seed records; Qwen no-think smoke 2/2 terminal.

## Analysis

`analysis/metrics_by_system.csv`, `exploratory_rank_stability.csv`, `bootstrap_rank_stability.csv` (1000 resamples), `exploratory_cost_summary.csv`, `predictive_validity.csv`; figures in `figures/`. All analyses are descriptive/pilot-level; repeats and paired variants are not treated as independent observations.
- Model-gradient summary: `analysis/model_gradient_summary.json`; supplemental protocol/audit and ablation plan are top-level pilot artifacts. Overall extension label: `CF_SIGNAL_WITH_CEILING`.

External API: `EXTERNAL_API_NOT_INCLUDED_YET` (no key, no calls).

## 2026-09-15 — H3 supplemental diagnostic validation (pre-results)

- Main frozen set remains immutable: 12 pairs, checksum
  `1959da877763ee1c22bff3f7d2832633275d7ee384c7282fc2c23596f833321d`.
- Added pre-results construct maps [`SUPPLEMENTAL_CONSTRUCT_MAP.md`](./SUPPLEMENTAL_CONSTRUCT_MAP.md) and
  [`SUPPLEMENTAL_CONSTRUCT_MAP_V2.md`](./SUPPLEMENTAL_CONSTRUCT_MAP_V2.md),
  expanded protocol, machine-readable intervention audit and candidate registry under
  `supplemental_diagnostic_v1/`.
- Real engine feasibility evidence retained from disposable RPC audit:
  `money` setter changed live engine state 7→8; `hands` and `discards` setters returned
  live counters and new hashes. Downstream hands/discards persistence and all
  independent Stage-B reference confirmations remain pending.
- Slot pressure has no direct setter and is marked `NOT_CONFIRMATORY_READY`; the
  installed `add` endpoint declares Joker property parameters, but live property
  branch purity is unverified. No JSON-only intervention was counted.
- Added [`ABLATION_AUDIT.md`](./ABLATION_AUDIT.md). The frozen input redundantly leaks
  affordability through `shop.cards[*].cost.buy` and the legal-action set, so the
  economy mask is not a clean ablation. [`ABLATION_PLAN.md`](./ABLATION_PLAN.md) now
  records `TARGETED_ABLATION_NOT_CLEAN` and a prospective hands/discards fallback only.
- Runtime recovery was attempted with the project-cached BalatroBot environment and
  `UV_TOOL_DIR=benchmark/.cache/tools`; repeated 30-second health checks on
  `127.0.0.1:12346` failed. Logs are retained under
  `supplemental_diagnostic_v1/runtime_logs*`; no fixture or fake checkpoint replaced
  the missing RPC.
- No supplemental model, ablation, watch replay or H3 result was run. The protocol is
  not frozen; current status is `REVISE_SUPPLEMENTAL_DESIGN`.
- Source change: `benchmark/src/balatro_cf/runtime.py` now keeps uvx tool locks inside
  the project cache, without changing experiment semantics. Regression: `pytest -q
  benchmark/tests` = 27 passed.
- Recovery command used for the health check (no credentials, no data mutation):
  `UV_CACHE_DIR=<repo>/benchmark/.cache UV_TOOL_DIR=<repo>/benchmark/.cache/tools
  uvx --offline --python <repo>/benchmark/.cache/python/cpython-3.13.3-windows-x86_64-none/python.exe
  balatrobot serve --platform windows --host 127.0.0.1 --port 12346 --love-path
  E:\\Software\\Steam\\steamapps\\common\\Balatro\\Balatro.exe --lovely-path
  E:\\Software\\Steam\\steamapps\\common\\Balatro\\version.dll --headless --fast`.
  The BalatroBot process started but failed its 30-second health check; no RPC
  endpoint was left running.
- The installed local OpenRPC spec declares `rpc.discover` and `add` parameters for
  Joker `edition`, `eternal`, `perishable` and `rental` (spec SHA-256
  `FA8FE0559B3EFA1155DCFCE2152F6A6D90486AF6CE081BB92720FD7CBDC52FBE`). Because the
  live endpoint was unavailable, this is a provisional capability audit; no property
  branch was executed or promoted.
- `supplemental_diagnostic_v1/rpc_discover_attempt_20260915.json` records the live
  discovery attempt and the refused-connection error.
