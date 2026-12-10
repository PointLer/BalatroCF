# Balatro-CF Pilot-01 Run Manifest

| Field | Value |
|---|---|
| Run ID | `PILOT01-RUNTIME-20260910-133935` |
| Started | 2026-09-10 13:39:35 +08:00 |
| Working directory | `D:\D_Desktop\CDC23重投\llm_agent_eval_study` |
| Scope | Runtime installation, RPC health, 2 dry runs, G1 fidelity, development-only intervention and reference audit |
| Models | None |
| Stage 0 | Not rerun |

## Runtime and installation provenance

| Component | Version / commit | Source | Installed path | File / manifest evidence |
|---|---|---|---|---|
| Balatro | 11.5; Steam build `17459173` | local Steam installation | `E:\Software\Steam\steamapps\common\Balatro\Balatro.exe` | EXE SHA256 `0D75FE164ACCF3312734D4B37AC98788DD15F0B8E4F9BB8B7F90C4E59DE93F47` |
| Lovely Injector | v0.9.0 | [official release](https://github.com/ethangreen-dev/lovely-injector/releases/tag/v0.9.0) | `E:\Software\Steam\steamapps\common\Balatro\version.dll` | DLL SHA256 `CCFED59E4D245B7802C684FC86708E0A937F584D6E07D1ECC11E8EAE22F9FC1A` |
| Steamodded | release `26.829.0`; manifest `1.1814.0` | [stable archive](https://download.smods.dev) | `%AppData%\Balatro\Mods\smods` | manifest and `version.lua` read after installation |
| DebugPlus | v1.5.3; commit `c5bc2b9bf19cbab39c555b38fd2376deb5963871` | [official release](https://github.com/WilsontheWolf/DebugPlus/releases/tag/v1.5.3) | `%AppData%\Balatro\Mods\DebugPlus` | `smods.json` version `1.5.3`; ZIP SHA256 `ECFB3999F974FC4A0B3E05258EE4D11C7B55467B90FBD8F2E8A0C3BAA8245139` |
| BalatroBot Lua mod | manifest `1.5.1` in v1.5.2 source tag; source commit `9052d76f14723293f6c6b2cecaa791a5c4ae68f3` | [official v1.5.2 source](https://github.com/coder/balatrobot/tree/v1.5.2) | `%AppData%\Balatro\Mods\balatrobot` | `balatrobot.json`, `balatrobot.lua`, `src/lua` copied |
| BalatroBot CLI | PyPI `1.5.2` | [PyPI package](https://pypi.org/project/balatrobot/1.5.2/) | uv-managed local cache | wheel SHA256 `0507542449BD614256B0C1468C7899185370D886485190F1B7D7F40BA77C9535` |

The official BalatroBot installation layout requires `smods`, `DebugPlus`, and `balatrobot` under `%AppData%/Balatro/Mods`; this layout was used for the live run. The CLI required the explicit Windows options `--love-path` and `--lovely-path` because the game is installed on `E:`.

## Commands executed

```text
uvx balatrobot serve --headless --fast --love-path "E:\Software\Steam\steamapps\common\Balatro\Balatro.exe" --lovely-path "E:\Software\Steam\steamapps\common\Balatro\version.dll"
$env:PYTHONPATH=(Resolve-Path 'benchmark\src').Path; python -m balatro_cf.cli rpc-health
python benchmark\.cache\run_20260910_runtime_133935\real_fidelity.py --output benchmark\outputs\pilot_01\run_20260910_runtime_133935\dry_run --seeds CFPILOT01D1 CFPILOT01D2
python benchmark\.cache\run_20260910_runtime_133935\real_fidelity.py --output benchmark\outputs\pilot_01\run_20260910_runtime_133935\fidelity --seeds CFPILOT01F01 ... CFPILOT01F20
python benchmark\.cache\run_20260910_runtime_133935\dev_audit.py --output benchmark\outputs\pilot_01\run_20260910_runtime_133935\development_retry
```

The first development audit attempt stopped on a CSV field-list bug before writing reference outputs; it was left intact and not overwritten. The corrected run is `development_retry`.

## Results

- RPC health: `{"status":"ok"}`; port 12346 reachable; Balatro PID `6996` remained running.
- Dry run: 2/2 pass.
- G1 fidelity: 20/20 pass. Each row compares normalized checkpoint load and two executions of the same `next_round` action.
- Development audit: 2 real SHOP pairs, each with base/causal/control; 6/6 audit rows pass.
- Causal intervention: engine money changed from 7 to 8, with only `$.money` in the normalized state diff.
- Control intervention: engine hash equals base; only mapping order of the observation was reversed.
- Reference audit: 6 real cases × 2 actions × 10 continuations = 120 real continuation calls; zero continuation failures.

## Output index

- [G1 fidelity CSV](./fidelity/fidelity_results.csv)
- [dry-run CSV](./dry_run/fidelity_results.csv)
- [development intervention audit](./development_retry/intervention_audit_dev.csv)
- [development reference audit](./development_retry/REFERENCE_AUDIT.md)
- [reference values](./development_retry/reference_results.json)

No LLM model ranking, full-game result, H1, H2, or H3 estimate was run in this run.
