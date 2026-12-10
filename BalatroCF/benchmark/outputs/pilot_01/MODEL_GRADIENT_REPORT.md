# Model gradient report

## Material Passport

- Artifact type: experiment result and model-gradient analysis
- Verification status: ANALYZED
- Provenance: frozen `BCF-PROTOCOL-001`; new local Qwen2.5-7B raw runs listed in `RUN_MANIFEST.md`

## Runtime and smoke

Qwen2.5-7B-Instruct (`qwen2.5:7b`, Ollama 0.34.0, Q4_K_M, context 8192, `http://127.0.0.1:11434/v1`) was pulled successfully on RTX 4070 12GB. Nine structured-action dev records were run (three sample pairs, one repeat), with no parse or transport errors. GPU memory was 12,282 MiB total and about 8,950 MiB free before the smoke. The 7B model was loaded sequentially; Qwen3-4B was not served concurrently.

## Frozen CF and ordinary results

| system | evaluation | runs/cases | regret | legal | causal flip | invariance error | Reliability@3 | avg tokens |
|---|---|---:|---:|---:|---:|---:|---:|---:|
| Qwen3-4B no-think | CF | 108/36 | 0.000 | 1.000 | 1.000 | 0.000 | 1.000 | 6099.9 |
| Qwen2.5-7B | CF | 108/36 | 0.0556 | 1.000 | 0.8333 | 0.000 | 0.9444 | 6097.3 |
| Qwen3-4B no-think | ordinary | 36/12 | 0.000 | 1.000 | n/a | n/a | 1.000 | 6096.7 |
| Qwen2.5-7B | ordinary | 36/12 | 0.000 | 1.000 | n/a | n/a | 1.000 | 6093.7 |

The six Qwen2.5 CF errors are concentrated in all three repeats of `R008-j_raised_fist-causal` and `R018-j_banner-causal`: the model selected `next_round` while the reference best action was `buy`. This gives a small but real ability gradient on the frozen set; ordinary checkpoint remains ceiling/degenerate for both models.

The distinction is descriptive rather than confirmatory: the seed-cluster regret interval for Qwen2.5-7B is [0, 0.2083] and its causal-flip interval is [0.5, 1.0], so the intervals still overlap the Qwen3-4B ceiling.

## Full-game

Qwen2.5-7B completed the same 20 fixed seeds with 20/20 terminal outcomes, 0/20 wins, 180 environment steps and 364,410 tokens. As with random, greedy and Qwen3-4B, the binary win outcome is floor-censored and cannot rank the systems. Mean steps (9.0) are exploratory descriptive traces only.

## Interpretation

The frozen main set has a clear ceiling effect for ordinary evaluation and for stronger agents on most CF pairs. Qwen2.5-7B is not uniformly perfect on CF, which is useful evidence that paired probes can expose a capability difference that ordinary base-only scoring misses. It remains a narrow, money-threshold-only gradient; it is not evidence of broad cross-family diagnostic validity.

**Overall evidence label: `CF_SIGNAL_WITH_CEILING`.** The paired metric detects a small difference between two real local LLMs, while ordinary and full-game remain respectively ceiling- and floor-limited.

## Second-family decision

Candidate: Mistral-7B-Instruct-v0.3 (Ollama, Q4_K_M, roughly 4–5 GB). The RTX 4070 had about 9.5 GB free VRAM, 6.6 GB available RAM and 291 GB free disk. An official Ollama pull was attempted but network throughput fell to about 1.6 MB/s at 27% (about 1.2/4.4 GB); it was stopped to avoid a projected 30+ minute download. No Mistral smoke or formal data was produced. Qwen2.5-7B remains the only new formal model in this round.
