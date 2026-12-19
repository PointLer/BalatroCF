# Changelog

## 2026-12-11 — Research realignment to CAEV-0.1 and repository revision (B0-R awaiting authorization)

- Realigned active scientific direction from `EGCPD-1.1` (counterfactual probe discovery) to `CAEV-0.1` (*When Do Short Evaluations Misrank Long-Horizon Agents? Contrast-Aware Evaluation under Budget Constraints*, `PROPOSED / NOT VALIDATED`), shifting from repeated environment engineering to falsifiable scientific hypothesis testing (H1–H4 / Gates G1–G5).
- Archived superseded documents intact under `notes/archive/`: `EXPERIMENT_PLAN_EGCPD-1.1_20261008.md`, `CODEX_NEXT_RUN_A6_COMPLETE_20261201.md`, `PLAN_CRITIQUE_EGCPD-1.0.md`, and `NEXT_PHASE_PLAN_20261007.md`.
- Saved the proposed offline Stage B0-R execution protocol at `试验方案/B0R_CONTRAST_EVALUATION.md`; kept `CODEX_NEXT_RUN.md` in `WAITING_FOR_AUTHORIZATION` (no B0-R run executed in this documentation revision).
- Added nearest-neighbor literature and novelty-risk matrix (`notes/contrast_eval_related_work.md`), updated red-team critique (`PLAN_CRITIQUE.md`), updated `PROJECT_PROGRESS.md` with the scientific gate matrix and explicit A.6 statistical denominators (`113` unique effective decision states, `10` unique candidate roots across `18/18` restores), and added root `REPRODUCIBILITY.md` distinguishing the public lightweight snapshot, full offline archive, and new B0-R execution path.
- Preserved all historical runs in `outputs/`, `benchmark/outputs/pilot_01/`, `configs/egcpd/protocol_lock.json`, and `BCF-A5-EVAL-v1.0` strictly read-only.

## 2026-12-01 — Stage A.6 completed (offline summary rebuild after reporting bug; Stage B draft only)

- Executed 6 fixed Seed × rule-policy trajectories (`SFQC9MERQW8`, `SFQUJBM6KCS` × G0/G1/G2; RED/WHITE; no LLM, no new Seed) on user-started Steam Balatro in confirmed `Balatro_CF_TEST` profile under frozen `BCF-A5-EVAL-v1.0`, after resolving initial save-guard/launcher diagnostics. Profile 1 `profile.jkr`/`save.jkr`/`meta.jkr` SHA-256 hashes matched accepted baseline before and after collection.
- Recorded 5 natural losses and 1 G2 trace budget-censored at the 80-action cap (Ante 3, not a natural loss); 167 state records (117 effective decision records, 113 unique effective decision semantic states, 159 unique full semantic states/observations), 18/18 checkpoint restore passes mapping to 10 unique candidate roots, 5/6 alternate branches executed, and 4 new restricted-scope QUALIFIED probes (separate from A.5's 3 QUALIFIED / 12 PARTIAL).
- Total A.6 live budget used: 539.792 s / 3600 s, 372 RPC calls, 0 RPC errors. Runner exited nonzero only in offline summary generation (`checkpoint_rows` undefined) after safe MENU cleanup; raw traces remained intact, a narrow reporting fix and offline rebuild (`scripts/rebuild_a6_summaries.py`) passed without rerunning the game.
- Evidence: `outputs/run_20261201_stage_a6_01/stage_a6_final_report.md` (top section authoritative; earlier preflight/block history preserved at bottom), `stage_a6_policy_comparison.md`, `stage_a6_cost_breakdown.csv`, and unauthorized offline draft `stage_b_proposed_protocol.md`.

## 2026-11-29 — Stage A.5-Close completed and BCF-A5-EVAL-v1.0 frozen

- Completed Stage A.5-Close (`outputs/run_20261129_stage_a5_close_01/`), validating `SELECTING_HAND` play/discard branches (`play(cards=[0])` / `discard(cards=[1])`) and 1/1 play replay from restored hand checkpoint, documenting the empty-inactive-section serialization delta between pre-save and post-load hashes, and certifying 3 restricted-scope QUALIFIED probes in total under A.5 (separate from 12 PARTIAL candidates).
- Froze restricted local evaluation protocol `BCF-A5-EVAL-v1.0` (`outputs/run_20261129_stage_a5_close_01/evaluation_protocol_v1.md`, SHA-256 `87950654967F94A445D57F5B5E15AC0037DC4399E56298394AAA4E1CCD281222`); 67 unit tests passed.

## 2026-11-29 — Stage A.5-Live completed; Stage A.6 awaiting authorization

- Live runtime matched the archived environment (Balatro 11.5 r1/build 17459173, Lovely 0.10.0, Steamodded 26.829.0, DebugPlus 1.5.3, BalatroBot 1.5.1); RPC health and real gamestate worked without restarting or reinstalling dependencies.
- Added a narrowly versioned `pack` action override to the Stage A.5 action surface after confirming the endpoint in Lua and executing real buy-pack → select/skip branches. OpenRPC discovery still omits `pack`; the discrepancy is preserved in the run manifest.
- Live-tested ordinary purchase, reroll, booster purchase/selection/skip, voucher purchase, consumable sale/use, including three distinct engine actions from the same full-Joker-slot Ante 3 root. Joker sale was withheld because the endpoint does not guard Eternal state and the observation does not expose that flag.
- Captured full sanitized observations for a real shop/hand trace: 4 effective decisions, 5 actions, including two discards. Play observation remains outstanding. Replayed the same trace from the same checkpoint with all 5 successor hashes equal.
- Stage A.5-Live produced 2 restricted-scope QUALIFIED probes and 12 PARTIAL candidates; A.5-1/2 remain partial, A.5-3 passed, A.5-4 passed only for explicitly listed action scopes. No full game, seed expansion, or LLM call occurred.
- New run and evidence: `outputs/run_20261129_stage_a5_live_01/`; tests: targeted 12 passed, full benchmark 67 passed. `CODEX_NEXT_RUN.md` now marks Stage A.6 as pending explicit user authorization.

## 2026-11-22 — Stage A run 47 started

- Registered 20 fresh seeds with `System.Random(20261168)`; zero exact collisions among 982 unique recorded seed strings. Seed-list SHA-256: `46CA170EA76D943B47214412F9994E85D2FA359095B903695A87D4EC0513B421`.
- Reused run 46's frozen environment, collector, policies, readiness gate, checkpoint audit, and budgets; no protocol change. Run 46 reached its 3600-second cap after 20/60 natural losses across six full seeds plus G0/G1 on seed 7, with G2 max Ante 4 and no Ante 7.
- Verified run 46 terminal GAME_OVER hash `7b2f7566cd7eda2fce9282f099c68641bef6ac45f5e82a7606a61e1508803b14`, reset to MENU, and confirmed RPC health/discovery, `play_ready`, Red Deck, and White Stake. Preparation evidence: `outputs/run_20261122_013057_stage_a_20seed_readycheck_47/raw/pre_batch_state_reset.json`.
- Collector preflight passed at `2026-11-22T01:33:19+08:00`; game 1/60 started under G0 seed `SFQ3Y6UT48L` (Python PID 39228). Frozen protocol/runtime/policies/readiness gate unchanged; no LLM/API calls.
- Run 47 reached the frozen 3600-second cap; the active G2 game ended naturally at `2026-11-22T02:46:46+08:00`. It completed 15/60 games (five complete seeds), all natural losses; 518 environment steps and 52 defeated blinds. Readiness 171/171 PASS; restore audits 11/11 PASS, including one Ante 5 restore. Highest trace Ante 6; Ante 7 not reached. Stage A remains incomplete; Stage B not started. Report and raw hashes: `outputs/run_20261122_013057_stage_a_20seed_readycheck_47/STAGE_A_BATCH_REPORT.md` and `RUN_MANIFEST.md`.

## 2026-11-22 — Stage A run 48 started

- Registered 20 fresh seeds with `System.Random(20261169)`; zero exact collisions among 1002 unique recorded seeds scanned in seed registries, run manifests, and protocol files. Seed-list SHA-256: `08550C1ED06C9D21C4D6EF9F89DAAA02FF09DE0E447367A4F98FDDC77050E003`.
- Reused run 47's frozen runtime, collector, policies, readiness gate, checkpoint criteria, and budgets; no protocol change. Run 47's G2 reached trace Ante 6 and passed one Ante 5 restore, but did not reach Ante 7.
- Verified run 47 terminal GAME_OVER hash `64fb03f914869d382fc33cacfbf4dff544a271f4b2c902c7465a71c94afdb9a8`, reset to MENU, and confirmed RPC health/discovery, `play_ready`, Red Deck, and White Stake. Preparation evidence: `outputs/run_20261122_025253_stage_a_20seed_readycheck_48/raw/pre_batch_state_reset.json`.
- Collector preflight passed at `2026-11-22T02:54:16+08:00`; game 1/60 started under G0 seed `SFQKAV5DZN7` (Python PID 27440). Frozen protocol/runtime/policies/readiness gate unchanged; no LLM/API calls.
- Run 48 reached the frozen 3600-second cap; active G2 ended naturally at `2026-11-22T03:59:44+08:00`. It completed 18/60 games across six complete seeds; all natural losses; 484 environment steps and 42 defeated blinds. Readiness 166/166 PASS; restore audits 11/11 PASS (G1 Ante 1=1; G2 Ante 1=6, Ante 3=4). G2 max trace Ante 4; no Ante 5/7. Stage A remains incomplete; Stage B not started. Report and hashes: `outputs/run_20261122_025253_stage_a_20seed_readycheck_48/STAGE_A_BATCH_REPORT.md` and `RUN_MANIFEST.md`.

## 2026-11-22 — Stage A run 49 started

- Registered 20 fresh seeds with `System.Random(20261170)`; zero exact collisions among 1022 unique recorded seeds scanned in seed registries, run manifests, and protocol files. Seed-list SHA-256: `E28C48CB9321237C47546EE6B2683635792C16DA646915FF29C4265CB5BE7F38`.
- Reused run 48's frozen runtime, collector, policies, readiness gate, checkpoint criteria, and budgets; no protocol change. Run 48 completed 18/60 losses across six full seeds, G2 maximum Ante 4 and no Ante 5/7 checkpoint.
- Verified run 48 terminal GAME_OVER hash `de3afa492078d63c860a3753b7d0a6469298f388e2b5a35c8d0e4549a004a7ae`, reset to MENU, and confirmed RPC health/discovery, `play_ready`, Red Deck, and White Stake. Preparation evidence: `outputs/run_20261122_040059_stage_a_20seed_readycheck_49/raw/pre_batch_state_reset.json`.
- Collector preflight passed at `2026-11-22T04:01:55+08:00`; game 1/60 started under G0 seed `SFQ4KJBTV5P` (Python PID 28136). Frozen protocol/runtime/policies/readiness gate unchanged; no LLM/API calls.
- Run 49 reached its frozen 3600-second cap between games at `2026-11-22T05:02:16+08:00`. It completed 17/60 games (five complete seeds plus G0/G1 on seed 6), all natural losses; 400 environment steps and 36 defeated blinds. Readiness 149/149 PASS; restore audits 8/8 PASS (G2 Ante 1=5, Ante 3=3). G2 max trace Ante 4; no Ante 5/7. Stage A remains incomplete; Stage B not started. Report and hashes: `outputs/run_20261122_040059_stage_a_20seed_readycheck_49/STAGE_A_BATCH_REPORT.md` and `RUN_MANIFEST.md`.

## 2026-11-22 — Stage A run 50 started

- Registered 20 fresh seeds with `System.Random(20261171)`; zero exact collisions among 1042 unique seeds scanned in seed registries, run manifests, and protocol files. Seed-list SHA-256: `D512C004BDCEDCB729F875C5D862B165EF9C7D213D1B19C612582C34E875EC22`.
- Reused run 49's frozen runtime, collector, policies, readiness gate, checkpoint criteria, and budgets; no protocol change. Run 49 completed 17/60 natural losses and G2 max trace Ante 4, no Ante 5/7 checkpoint.
- Verified run 49 terminal GAME_OVER hash `3657a675ec6307453bb99ff38720dbb57a84b1bf5e90ad62c6486dcd4ff2feac`, reset to MENU, and confirmed RPC health/discovery, `play_ready`, Red Deck, and White Stake. Preparation evidence: `outputs/run_20261122_050333_stage_a_20seed_readycheck_50/raw/pre_batch_state_reset.json`.
- Collector preflight passed at `2026-11-22T05:05:03+08:00`; game 1/60 started under G0 seed `SFQMV9H8QJ5` (Python PID 47884). Frozen protocol/runtime/policies/readiness gate unchanged; no LLM/API calls.
- Run 50 reached the frozen 3600-second cap; active G2 ended naturally at `2026-11-22T06:09:48+08:00`. It completed 18/60 games across six complete seeds, all natural losses; 465 environment steps and 42 defeated blinds. Readiness 156/156 PASS; restore audits 12/12 PASS (G2 Ante 1=6, Ante 3=6). G2 max trace Ante 3; no Ante 5/7. Stage A remains incomplete; Stage B not started. Report and hashes: `outputs/run_20261122_050333_stage_a_20seed_readycheck_50/STAGE_A_BATCH_REPORT.md` and `RUN_MANIFEST.md`.

## 2026-11-22 — Stage A run 51 started

- Registered 20 fresh seeds with `System.Random(20261172)`; zero exact collisions among 1062 unique seeds scanned in seed registries, run manifests, and protocol files. Seed-list SHA-256: `70EE5E18CD9650F515C504B1B028AEB95CE09F6F37408CF7193A77691E9A7D3D`.
- Reused run 50's frozen runtime, collector, policies, readiness gate, checkpoint criteria, and budgets; no protocol change. Run 50 completed 18/60 natural losses, G2 max trace Ante 3, no Ante 5/7 checkpoint.
- Verified run 50 terminal GAME_OVER hash `4a8e45f50d2e006aeb42847253a402587066268fed9c4989df7f760ce64a3c22`, reset to MENU, and confirmed RPC health/discovery, `play_ready`, Red Deck, and White Stake. Preparation evidence: `outputs/run_20261122_061117_stage_a_20seed_readycheck_51/raw/pre_batch_state_reset.json`.
- Collector preflight passed at `2026-11-22T06:12:36+08:00`; game 1/60 started under G0 seed `SFQ56WQNJYM` (Python PID 48816). Frozen protocol/runtime/policies/readiness gate unchanged; no LLM/API calls.

## 2026-11-21 — Stage A run 34 completed at batch cap

- Run `run_20261121_105300_stage_a_20seed_readycheck_34` completed 15/60 games across five shared seeds; all 15 ended in natural loss. Totals: 513 environment steps and 54 defeated-blind events. G2 reached Ante 5 and passed real checkpoint restore there on two seeds; no Ante 7 checkpoint, so Stage A remains incomplete and Stage B has not started.
- Readiness checks 141/141 PASS and checkpoint restore audits 12/12 PASS. No truncations, action/restore errors, protocol changes, or LLM/API calls. The 3600-second cap stopped further seed starts after the active G2 game finished.
- Report and run hashes: `outputs/run_20261121_105300_stage_a_20seed_readycheck_34/STAGE_A_BATCH_REPORT.md` and `RUN_MANIFEST.md`.

## 2026-11-21 — Stage A run 35 completed at batch cap

- Run `run_20261121_120600_stage_a_20seed_readycheck_35` completed 19/60 games: six complete shared seeds plus G0 on seed 7. All 19 games ended in natural loss; totals were 434 environment steps and 34 defeated-blind events.
- Readiness checks 155/155 PASS; real checkpoint restore audits 9/9 PASS (G2 Ante 1=6, Ante 3=3). G2 maximum recorded Ante was 4; no Ante 5/7 checkpoint. Stage A remains incomplete; Stage B not started.
- No protocol, policy, scoring, runtime, or LLM/API changes. The 3600-second cap stopped further games after the active G0 finished. Report and raw hashes: `outputs/run_20261121_120600_stage_a_20seed_readycheck_35/STAGE_A_BATCH_REPORT.md` and `RUN_MANIFEST.md`.

## 2026-11-21 — Stage A run 36 started

- Registered 20 fresh seeds using `System.Random(20261157)`; zero exact collisions among 762 unique recorded seed strings. Seed-list SHA-256: `B3578CB47657C0CFD629108B2AD2A38B1F88354997D7CF84C8067146A43622B6`.
- Verified run 35 final GAME_OVER hash against its raw record, reset to MENU, and checked RPC health/discovery plus `play_ready`, Red Deck, and White Stake. Preparation evidence: `outputs/run_20261121_131000_stage_a_20seed_readycheck_36/raw/pre_batch_state_reset.json`.
- Collector preflight passed and game 1/60 began with G0 seed `SFQBSGLYHA7` (desktop execution session 75541). Frozen protocol/runtime/policies/readiness gate unchanged; no LLM/API calls.

## 2026-11-21 — Stage A run 36 completed at batch cap

- Run 36 completed 18/60 games across six complete seeds, all natural losses; 504 environment steps, 51 defeated-blind events. G2 reached Ante 5 and passed restore audit once; no Ante 7 checkpoint.
- Readiness checks 163/163 PASS; restore audits 12/12 PASS. No truncations, action/restore errors, protocol changes, or LLM/API calls. Stage A remains incomplete; Stage B not started.
- Detailed report and hashes: `outputs/run_20261121_131000_stage_a_20seed_readycheck_36/STAGE_A_BATCH_REPORT.md` and `RUN_MANIFEST.md`.

## 2026-11-21 — Stage A run 37 started

- Registered 20 fresh seeds using `System.Random(20261158)`; zero exact collisions among 782 unique recorded seed strings. Seed-list SHA-256: `BC9CA7BC53DEF03042D2950CDDAFEDA7E08DE3330147A8FE77EE19D22CDDA685`.
- Verified run 36 final GAME_OVER hash, reset to MENU, and confirmed RPC health/discovery, `play_ready`, Red Deck, and White Stake. Preparation evidence: `outputs/run_20261121_142500_stage_a_20seed_readycheck_37/raw/pre_batch_state_reset.json`.
- Collector preflight passed and game 1/60 began under G0 seed `SFQT36QDCPM` (desktop execution session 56734). Frozen protocol/runtime/policies/readiness gate unchanged; no LLM/API calls.

## 2026-11-21 — Stage A run 37 completed at batch cap

- Run 37 completed 20/60 games (six complete seeds plus G0/G1 on seed 7), all natural losses; 426 environment steps, 34 defeated-blind events. G2 maximum recorded Ante was 4; no Ante 5/7 checkpoint.
- Readiness checks 166/166 PASS; checkpoint restore audits 10/10 PASS. No truncations, action/restore errors, protocol changes, or LLM/API calls. Stage A remains incomplete; Stage B not started.
- Detailed report and raw hashes: `outputs/run_20261121_142500_stage_a_20seed_readycheck_37/STAGE_A_BATCH_REPORT.md` and `RUN_MANIFEST.md`.

## 2026-11-21 — Stage A run 38 started

- Registered 20 fresh seeds with `System.Random(20261159)`; zero exact collisions among 802 unique recorded seed strings. Seed-list SHA-256: `11FCAF91470C5DA90F2133F2EE3E5535168C3005E846A793F8839B0EF3459BEF`.
- Verified run 37 final GAME_OVER hash, reset to MENU, and confirmed RPC health/discovery, `play_ready`, Red Deck, and White Stake. Preparation evidence: `outputs/run_20261121_153000_stage_a_20seed_readycheck_38/raw/pre_batch_state_reset.json`.
- Collector preflight passed and game 1/60 began under G0 seed `SFQCDVZT965` (desktop execution session 31652). Frozen protocol/runtime/policies/readiness gate unchanged; no LLM/API calls.

## 2026-11-21 — Stage A run 38 completed at batch cap

- Run 38 completed 15/60 games across five complete seeds, all natural losses; 436 environment steps and 44 defeated-blind events. G2 maximum recorded Ante was 4; no Ante 5/7 checkpoint.
- Readiness checks 138/138 PASS; checkpoint restore audits 10/10 PASS. No truncations, action/restore errors, protocol changes, or LLM/API calls. Stage A remains incomplete; Stage B not started.
- Detailed report and raw hashes: `outputs/run_20261121_153000_stage_a_20seed_readycheck_38/STAGE_A_BATCH_REPORT.md` and `RUN_MANIFEST.md`.

## 2026-11-21 — Stage A run 39 started

- Registered 20 fresh seeds with `System.Random(20261160)`; zero exact collisions among 822 unique recorded seed strings. Seed-list SHA-256: `27DBE33E1C6117B1893F666F727CF6FF2878F612703C3FA865286D4E3FA05E25`.
- Verified run 38 final GAME_OVER hash, reset to MENU, and confirmed RPC health/discovery, `play_ready`, Red Deck, and White Stake. Preparation evidence: `outputs/run_20261121_164000_stage_a_20seed_readycheck_39/raw/pre_batch_state_reset.json`.
- Collector preflight passed and game 1/60 began under G0 seed `SFQVMJ7A4LP` (desktop execution session 5088). Frozen protocol/runtime/policies/readiness gate unchanged; no LLM/API calls.

## 2026-11-21 — Stage A run 39 completed at batch cap

- Run 39 completed 20/60 games (six complete seeds plus G0/G1 on seed 7), all natural losses; 446 environment steps and 38 defeated-blind events. G2 maximum recorded Ante was 4; no Ante 5/7 checkpoint.
- Readiness checks 152/152 PASS; checkpoint restore audits 9/9 PASS. No truncations, action/restore errors, protocol changes, or LLM/API calls. Stage A remains incomplete; Stage B not started.
- Detailed report and raw hashes: `outputs/run_20261121_164000_stage_a_20seed_readycheck_39/STAGE_A_BATCH_REPORT.md` and `RUN_MANIFEST.md`.

## 2026-11-21 — Stage A run 40 started

- Registered 20 fresh seeds with `System.Random(20261161)`; zero exact collisions among 842 unique recorded seed strings. Seed-list SHA-256: `E8D87D152DA6267B98A3C92F1F3C19A1288FF683121473DEC63B6CFA082949AD`.
- Verified run 39 final GAME_OVER hash, reset to MENU, and confirmed RPC health/discovery, `play_ready`, Red Deck, and White Stake. Preparation evidence: `outputs/run_20261121_174000_stage_a_20seed_readycheck_40/raw/pre_batch_state_reset.json`.
- Collector preflight passed and game 1/60 began under G0 seed `SFQEX9FRZ36` (desktop execution session 24600). Frozen protocol/runtime/policies/readiness gate unchanged; no LLM/API calls.

## 2026-11-21 — Stage A run 40 completed at batch cap

- Completed 18/60 natural rule-policy games across six shared seeds; all were losses. Totals: 478 environment steps and 45 defeated-blind events. G2 reached and passed restore audit at Ante 5 once (`SFQXGRL8KUY`); no Ante 7 checkpoint.
- Readiness checks 173/173 PASS; checkpoint restore audits 12/12 PASS (G2 Ante 1=6, Ante 3=4, Ante 5=1; G1 Ante 1=1). No truncations, action/restore errors, protocol changes, or LLM/API calls.
- The 3600-second cap stopped new game starts; the active G2 game was allowed to finish naturally. Stage A remains incomplete; Stage B not started. Report and raw hashes: `outputs/run_20261121_174000_stage_a_20seed_readycheck_40/STAGE_A_BATCH_REPORT.md` and `RUN_MANIFEST.md`.

## 2026-11-21 — Stage A run 41 started

- Registered 20 fresh seeds with `System.Random(20261162)`; zero exact collisions among 862 unique recorded seed strings. Seed-list SHA-256: `8176189DB329F517DD27503BE90CA08B84C956B9CAF7F58DAA5AE5E8189422B9`.
- Verified run 40 final GAME_OVER hash `132dfb77b182f8ebfffa7f214995888ab88ca57c63b3c199e6041404462d6783`, reset to MENU, and confirmed RPC health/discovery, `play_ready`, Red Deck, and White Stake. Evidence: `outputs/run_20261121_185306_stage_a_20seed_readycheck_41/raw/pre_batch_state_reset.json`.
- Collector preflight passed at `2026-11-21T18:54:49+08:00`; game 1/60 started under G0 seed `SFQW8XL6SGN` (desktop execution session 29531). Frozen protocol/runtime/policies/readiness gate unchanged; no LLM/API calls.

## 2026-11-21 — Stage A run 41 completed at batch cap

- Completed 21/60 natural rule-policy games across seven shared seeds; all were losses. Totals: 465 environment steps and 43 defeated-blind events. G2 max Ante was 4; this batch added no Ante 5/7 checkpoint.
- Readiness checks 174/174 PASS; checkpoint restore audits 11/11 PASS (G2 Ante 1=7, Ante 3=3; G1 Ante 1=1). No truncations, action/restore errors, protocol changes, or LLM/API calls.
- The 3600-second cap stopped new game starts; the active G2 game was allowed to finish naturally. Stage A remains incomplete; Stage B not started. Report and raw hashes: `outputs/run_20261121_185306_stage_a_20seed_readycheck_41/STAGE_A_BATCH_REPORT.md` and `RUN_MANIFEST.md`.

## 2026-11-21 — Stage A run 42 started

- Registered 20 fresh seeds with `System.Random(20261163)`; zero exact collisions among 882 unique recorded seed strings. Seed-list SHA-256: `38E31B8FEB90FACB7A61B8C234CC43BBA1B7148B0E17468A34CE1769214CD9AD`.
- Verified run 41 final GAME_OVER hash `edad657da83faaecd2a8606c645514f7fc60a5b3b3c47583550c79604eab845a`, reset to MENU, and confirmed RPC health/discovery, `play_ready`, Red Deck, and White Stake. Evidence: `outputs/run_20261121_200730_stage_a_20seed_readycheck_42/raw/pre_batch_state_reset.json`.
- Collector preflight passed at `2026-11-21T20:08:35+08:00`; game 1/60 started under G0 seed `SFQFJPVNSZ7` (desktop execution session 67632). Frozen protocol/runtime/policies/readiness gate unchanged; no LLM/API calls.

## 2026-11-21 — Stage A run 42 completed at batch cap

- Completed 17/60 natural rule-policy games (five complete shared seeds plus G0/G1 on seed 6); all were losses. Totals: 425 environment steps and 40 defeated-blind events. G2 max Ante was 4; this batch added no Ante 5/7 checkpoint.
- Readiness checks 149/149 PASS; checkpoint restore audits 11/11 PASS (G2 Ante 1=5, Ante 3=4; G1 Ante 1=2). No truncations, action/restore errors, protocol changes, or LLM/API calls.
- The 3600-second cap stopped new game starts after the active G1 game ended naturally. Stage A remains incomplete; Stage B not started. Report and raw hashes: `outputs/run_20261121_200730_stage_a_20seed_readycheck_42/STAGE_A_BATCH_REPORT.md` and `RUN_MANIFEST.md`.

## 2026-11-21 — Stage A run 43 started

- Registered 20 fresh seeds with `System.Random(20261164)`; zero exact collisions among 902 unique recorded seed strings. Seed-list SHA-256: `9F7D81FCC44BB81FF955BA75D3F1005F53C4D0DF07A3BE067630AB4765045630`.
- Verified run 42 final GAME_OVER hash `b026afbe7ac99476576418270e52d7ad0308128548880f732bcc7095a1ceec81`, reset to MENU, and confirmed RPC health/discovery, `play_ready`, Red Deck, and White Stake. Evidence: `outputs/run_20261121_211054_stage_a_20seed_readycheck_43/raw/pre_batch_state_reset.json`.
- Collector preflight passed at `2026-11-21T21:12:03+08:00`; game 1/60 started under G0 seed `SFQYTC35LEP` (desktop execution session 78629). Frozen protocol/runtime/policies/readiness gate unchanged; no LLM/API calls.

## 2026-11-21 — Stage A run 43 completed at batch cap

- Completed 18/60 natural rule-policy games across six shared seeds; all were losses. Totals: 466 environment steps and 41 defeated-blind events. G2 max Ante was 4; this batch added no Ante 5/7 checkpoint.
- Readiness checks 156/156 PASS; checkpoint restore audits 10/10 PASS (G2 Ante 1=6, Ante 3=4). No truncations, action/restore errors, protocol changes, or LLM/API calls.
- The 3600-second cap stopped new game starts; the active G2 game was allowed to finish naturally. Stage A remains incomplete; Stage B not started. Report and raw hashes: `outputs/run_20261121_211054_stage_a_20seed_readycheck_43/STAGE_A_BATCH_REPORT.md` and `RUN_MANIFEST.md`.

## 2026-11-21 — Stage A run 44 started

- Registered 20 fresh seeds with `System.Random(20261165)`; zero exact collisions among 922 unique recorded seed strings. Seed-list SHA-256: `20C26F84AFECB3F53FC7A17E6517A9D1369993112A4E2BD02DA9EE37D18F9BCE`.
- Verified run 43 final GAME_OVER hash `e4043b5ab78fb7f650e5ddc88e2597a18236ea178f4ffe5d1dd422cf022b30f8`, reset to MENU, and confirmed RPC health/discovery, `play_ready`, Red Deck, and White Stake. Evidence: `outputs/run_20261121_221829_stage_a_20seed_readycheck_44/raw/pre_batch_state_reset.json`.
- Collector preflight passed at `2026-11-21T22:19:37+08:00`; game 1/60 started under G0 seed `SFQG529JFU6` (desktop execution session 49924). Frozen protocol/runtime/policies/readiness gate unchanged; no LLM/API calls.

## 2026-11-21 — Stage A run 44 completed at batch cap

- Completed 15/60 natural rule-policy games across five shared seeds; all were losses. Totals: 427 environment steps and 41 defeated-blind events. G2 max Ante was 4; this batch added no Ante 5/7 checkpoint.
- Readiness checks 148/148 PASS; checkpoint restore audits 11/11 PASS (G2 Ante 1=5, Ante 3=5; G1 Ante 1=1). No truncations, action/restore errors, protocol changes, or LLM/API calls.
- The 3600-second cap stopped new game starts; the active G2 game was allowed to finish naturally. Stage A remains incomplete; Stage B not started. Report and raw hashes: `outputs/run_20261121_221829_stage_a_20seed_readycheck_44/STAGE_A_BATCH_REPORT.md` and `RUN_MANIFEST.md`.

## 2026-11-21 — Stage A run 45 started

- Registered 20 fresh seeds with `System.Random(20261166)`; zero exact collisions among 942 unique recorded seed strings. Seed-list SHA-256: `C18CBB8A24B0F25EBA9FC7437279D6BF597762768C389F1D697837EFC67932C6`.
- Verified run 44 final GAME_OVER hash `9e97eb703613a5270ae34dc71ca473c0f8ecf9c5f8bbf2401714128667d5e2b3`, reset to MENU, and confirmed RPC health/discovery, `play_ready`, Red Deck, and White Stake. Evidence: `outputs/run_20261121_232126_stage_a_20seed_readycheck_45/raw/pre_batch_state_reset.json`.
- Collector preflight passed at `2026-11-21T23:22:32+08:00`; game 1/60 started under G0 seed `SFQZERG2CAQ` (desktop execution session 49265). Frozen protocol/runtime/policies/readiness gate unchanged; no LLM/API calls.

## 2026-11-22 — Stage A run 45 completed at batch cap

- Completed 18/60 natural rule-policy games across six shared seeds; all were losses. Totals: 432 environment steps and 38 defeated-blind events. G2 max Ante was 4; this batch added no Ante 5/7 checkpoint.
- Readiness checks 155/155 PASS; checkpoint restore audits 10/10 PASS (G2 Ante 1=6, Ante 3=4). No truncations, action/restore errors, protocol changes, or LLM/API calls.
- The 3600-second cap stopped new game starts; the active G2 game was allowed to finish naturally. Stage A remains incomplete; Stage B not started. Report and raw hashes: `outputs/run_20261121_232126_stage_a_20seed_readycheck_45/STAGE_A_BATCH_REPORT.md` and `RUN_MANIFEST.md`.

## 2026-11-22 — Stage A run 46 started

- Registered 20 fresh seeds with `System.Random(20261167)`; zero exact collisions among 962 unique recorded seed strings. Seed-list SHA-256: `03CF13C1FC38CA41A6854E9CA3C30927BC2EC09F29DA8EACDA9C3E0F78575E61`.
- Verified run 45 final GAME_OVER hash `6d8fe6f78541256489041ca5a96089f129c84b37f969db0267d9254cdeebdc82`, reset to MENU, and confirmed RPC health/discovery, `play_ready`, Red Deck, and White Stake. Evidence: `outputs/run_20261122_002558_stage_a_20seed_readycheck_46/raw/pre_batch_state_reset.json`.
- Collector preflight passed at `2026-11-22T00:27:05+08:00`; game 1/60 started under G0 seed `SFQJQFRE8T6` (desktop execution session 80358). Frozen protocol/runtime/policies/readiness gate unchanged; no LLM/API calls.

## 2026-11-22 — Stage A run 46 completed at batch cap

- Completed 20/60 natural rule-policy games (six complete shared seeds plus G0/G1 on seed 7); all were losses. Totals: 433 environment steps and 39 defeated-blind events. G2 max Ante was 4; this batch added no Ante 5/7 checkpoint.
- Readiness checks 156/156 PASS; checkpoint restore audits 9/9 PASS (G2 Ante 1=6, Ante 3=2; G1 Ante 1=1). No truncations, action/restore errors, protocol changes, or LLM/API calls.
- The 3600-second cap stopped new game starts after the active G1 game ended naturally. Stage A remains incomplete; Stage B not started. Report and raw hashes: `outputs/run_20261122_002558_stage_a_20seed_readycheck_46/STAGE_A_BATCH_REPORT.md` and `RUN_MANIFEST.md`.

## 2026-11-22 — Stage A run 46 started

- Registered 20 fresh seeds with `System.Random(20261167)`; zero exact collisions among 962 unique recorded seed strings. Seed-list SHA-256: `03CF13C1FC38CA41A6854E9CA3C30927BC2EC09F29DA8EACDA9C3E0F78575E61`.
- Verified run 45 final GAME_OVER hash `6d8fe6f78541256489041ca5a96089f129c84b37f969db0267d9254cdeebdc82`, reset to MENU, and confirmed RPC health/discovery, `play_ready`, Red Deck, and White Stake. Evidence: `outputs/run_20261122_002558_stage_a_20seed_readycheck_46/raw/pre_batch_state_reset.json`.
- Collector preflight passed at `2026-11-22T00:27:05+08:00`; game 1/60 started under G0 seed `SFQJQFRE8T6` (desktop execution session 80358). Frozen protocol/runtime/policies/readiness gate unchanged; no LLM/API calls.

## 2026-11-21 — Stage A run 45 started

- Registered 20 fresh seeds with `System.Random(20261166)`; zero exact collisions among 942 unique recorded seed strings. Seed-list SHA-256: `C18CBB8A24B0F25EBA9FC7437279D6BF597762768C389F1D697837EFC67932C6`.
- Verified run 44 final GAME_OVER hash `9e97eb703613a5270ae34dc71ca473c0f8ecf9c5f8bbf2401714128667d5e2b3`, reset to MENU, and confirmed RPC health/discovery, `play_ready`, Red Deck, and White Stake. Evidence: `outputs/run_20261121_232126_stage_a_20seed_readycheck_45/raw/pre_batch_state_reset.json`.
- Collector preflight passed at `2026-11-21T23:22:32+08:00`; game 1/60 started under G0 seed `SFQZERG2CAQ` (desktop execution session 49265). Frozen protocol/runtime/policies/readiness gate unchanged; no LLM/API calls.

## 2026-11-21 — Stage A run 44 started

- Registered 20 fresh seeds with `System.Random(20261165)`; zero exact collisions among 922 unique recorded seed strings. Seed-list SHA-256: `20C26F84AFECB3F53FC7A17E6517A9D1369993112A4E2BD02DA9EE37D18F9BCE`.
- Verified run 43 final GAME_OVER hash `e4043b5ab78fb7f650e5ddc88e2597a18236ea178f4ffe5d1dd422cf022b30f8`, reset to MENU, and confirmed RPC health/discovery, `play_ready`, Red Deck, and White Stake. Evidence: `outputs/run_20261121_221829_stage_a_20seed_readycheck_44/raw/pre_batch_state_reset.json`.
- Collector preflight passed at `2026-11-21T22:19:37+08:00`; game 1/60 started under G0 seed `SFQG529JFU6` (desktop execution session 49924). Frozen protocol/runtime/policies/readiness gate unchanged; no LLM/API calls.

## 2026-11-21 — Stage A run 43 started

- Registered 20 fresh seeds with `System.Random(20261164)`; zero exact collisions among 902 unique recorded seed strings. Seed-list SHA-256: `9F7D81FCC44BB81FF955BA75D3F1005F53C4D0DF07A3BE067630AB4765045630`.
- Verified run 42 final GAME_OVER hash `b026afbe7ac99476576418270e52d7ad0308128548880f732bcc7095a1ceec81`, reset to MENU, and confirmed RPC health/discovery, `play_ready`, Red Deck, and White Stake. Evidence: `outputs/run_20261121_211054_stage_a_20seed_readycheck_43/raw/pre_batch_state_reset.json`.
- Collector preflight passed at `2026-11-21T21:12:03+08:00`; game 1/60 started under G0 seed `SFQYTC35LEP` (desktop execution session 78629). Frozen protocol/runtime/policies/readiness gate unchanged; no LLM/API calls.

## 2026-11-21 — Stage A run 42 started

- Registered 20 fresh seeds with `System.Random(20261163)`; zero exact collisions among 882 unique recorded seed strings. Seed-list SHA-256: `38E31B8FEB90FACB7A61B8C234CC43BBA1B7148B0E17468A34CE1769214CD9AD`.
- Verified run 41 final GAME_OVER hash `edad657da83faaecd2a8606c645514f7fc60a5b3b3c47583550c79604eab845a`, reset to MENU, and confirmed RPC health/discovery, `play_ready`, Red Deck, and White Stake. Evidence: `outputs/run_20261121_200730_stage_a_20seed_readycheck_42/raw/pre_batch_state_reset.json`.
- Collector preflight passed at `2026-11-21T20:08:35+08:00`; game 1/60 started under G0 seed `SFQFJPVNSZ7` (desktop execution session 67632). Frozen protocol/runtime/policies/readiness gate unchanged; no LLM/API calls.

## 2026-11-20 — Stage A run 23 archived

- 18/60 natural rule-policy games completed over six preregistered seeds before the unchanged 3600-second cap; 427 environment steps, 40 defeated-blind events, all losses.
- Snapshot save/restore audits passed 10/10 (Ante 1=6, Ante 3=3, Ante 5=1, Ante 7=0); readiness passed 156/156. Added a verified Ante 5 checkpoint (`G2_public_hand_greedy / SFQVR3M9K2N`); no Ante 7 checkpoint.
- No protocol, policy, metric, runtime, or frozen-data changes. Full report and raw hashes are in `outputs/run_20261120_220934_stage_a_20seed_readycheck_23/`.

## 2026-11-20 — Stage A run 24 started

- Registered fresh seed batch `run_20261120_232126_stage_a_20seed_readycheck_24` with RNG seed 20261145; 20 seeds, zero exact collisions among 2240 scanned recorded seed strings.
- Verified run 23 final GAME_OVER hash against its raw record; returned to MENU and confirmed RPC health/discovery, `play_ready`, Red Deck, and White Stake. Collector preflight passed and G0 game 1/60 began.
- Frozen collector/runtime/policies/budgets unchanged; no LLM/API. Run-local evidence and manifest are under `outputs/run_20261120_232126_stage_a_20seed_readycheck_24/`.

## 2026-11-21 — Stage A run 24 archived

- 18/60 natural rule-policy games completed over six preregistered seeds before the unchanged cap; 485 steps, 42 defeated-blind events, all losses, maximum Ante 4.
- Snapshot restore audits passed 9/9 (Ante 1=6, Ante 3=3, Ante 5=0, Ante 7=0); readiness passed 158/158. No new Ante 5/7 checkpoint; Ante 7 gate remains unmet.
- No protocol, policy, metric, runtime, or frozen-data changes. Full report and hashes are in `outputs/run_20261120_232126_stage_a_20seed_readycheck_24/`.

## 2026-11-21 — Stage A run 25 started

- Registered 20 fresh seeds with RNG seed 20261146; zero exact collisions among 2320 scanned recorded seed strings.
- Verified run 24 final GAME_OVER hash, returned to MENU, and confirmed RPC health/discovery, `play_ready`, Red Deck, and White Stake. Batch preparation is under `outputs/run_20261121_003041_stage_a_20seed_readycheck_25/`.

## 2026-11-21 — Stage A run 25 archived

- 18/60 natural rule-policy games completed over six preregistered seeds before the unchanged cap; 498 steps, 43 defeated-blind events, all losses, maximum Ante 4.
- Snapshot restore audits passed 11/11 (Ante 1=7, Ante 3=4, Ante 5=0, Ante 7=0); readiness passed 173/173. No Ante 5/7 checkpoint; Ante 7 remains unmet.
- No protocol, policy, metric, runtime, or frozen-data changes. Full report and hashes are in `outputs/run_20261121_003041_stage_a_20seed_readycheck_25/`.

## 2026-11-21 — Stage A run 26 started

- Registered 20 fresh seeds with RNG seed 20261147; zero exact collisions among 2404 scanned recorded seed strings.
- Verified run 25 final GAME_OVER hash, returned to MENU, and confirmed RPC health/discovery, `play_ready`, Red Deck, and White Stake. Batch preparation is under `outputs/run_20261121_014123_stage_a_20seed_readycheck_26/`.

## 2026-11-17 — Stage A legal-action validity fix

- `benchmark/src/balatro_cf/full_game.py`: shop action enumeration now excludes TAROT/PLANET/SPECTRAL/CONSUMABLE purchases when the observed consumable count is at its known slot limit. Unknown capacity is not assumed full. This prevents an engine-rejected action from being presented as legal.
- Added `benchmark/tests/test_balatro_cf_full_game_legal_actions.py` for full-slot rejection, available-slot acceptance, and unknown-capacity behavior.
- Triggering evidence: partial run `outputs/run_20261117_110045_stage_a_20seed/` stopped on seed `SFAY7DAYUU8`, greedy policy, Ante 3, shop. The attempted purchase was shop card index 1, a PLANET consumable, while `consumables.count=2` and `limit=2`; BalatroBot returned `-32001 Cannot purchase consumable card, consumable slots are full`.
- The partial run and its raw error are preserved unchanged. The fix changes only legal-action enumeration; no policy, score, intervention, frozen set, or global plan was changed. A fresh run id is required so pre-fix and post-fix observations are not mixed.

## 2026-11-19 — Stage A third collector policy integration

- `benchmark/src/balatro_cf/full_game.py`: SELECTING_HAND now enumerates all 1–5-card play subsets and, when discards remain, all 1–5-card discard subsets, subject to the observed highlighted limit. The legacy preferred play and one-card discard remain first to preserve the deterministic greedy baseline's non-shop default. The action interface is now broader than the prior restricted list, so a fresh run is required for all policies.
- `benchmark/src/balatro_cf/agents.py`: added `PublicHandGreedyAgent`, using existing `PublicHandHeuristic` for non-shop phases and existing `GreedyEconomyAgent` for SHOP. It validates the chosen action against the enumerated action list; no heuristic behavior was copied into a second implementation.
- `benchmark/tests/test_balatro_cf_full_game_legal_actions.py`: added full subset-count/order/uniqueness tests and policy/action integration tests.
- Verification: `D:\Anaconda\python.exe -m pytest -q benchmark\tests` → 55 passed.
- Motivation: prior Stage A yielded only seven snapshots, none at Ante 5/7, and documented that `PublicHandHeuristic` could not act through the restricted play/discard list. This is a runner capability expansion; it does not modify reference values, scoring, frozen sets, prompts, or model results.

## 2026-11-20 — Stage A run 09

- Executed `run_20261120_061328_stage_a_20seed_readycheck_09` with unchanged `BCF-PROTOCOL-001`, three fixed rule policies, and the previously validated play-readiness gate; no source-code or protocol changes.
- 17 games completed across six seeds before the 3600-second cap; 169/169 play-readiness checks and 10/10 Ante 1/3 checkpoint restore audits passed. Maximum observed Ante was 4; no Ante 5/7 checkpoint was added. Full details and raw hashes are in `outputs/run_20261120_061328_stage_a_20seed_readycheck_09/STAGE_A_BATCH_REPORT.md`.

## 2026-11-20 — Stage A run 10

- Executed `run_20261120_071905_stage_a_20seed_readycheck_10` with the same frozen protocol, runtime, three rule policies, and validated readiness gate. No code/protocol change and no LLM/API calls.
- 15 games completed across five seeds before the 3600-second cap; 173/173 readiness checks and 10/10 Ante 1/3 checkpoint restore audits passed. Maximum Ante was 4; no Ante 5/7 checkpoint was added. Full details and raw hashes are in `outputs/run_20261120_071905_stage_a_20seed_readycheck_10/STAGE_A_BATCH_REPORT.md`.

## 2026-11-20 — Stage A run 11

- Continued the unchanged frozen Stage A protocol/runtime with a fresh preregistered seed list; no code, policy, metric, or protocol changes, and no LLM/API calls.
- 20 games completed across seven seeds before the 3600-second cap; all were natural losses. There were 466 environment steps, 42 defeated-blind events, 11/11 snapshot save/restore audits PASS, and 175/175 play-readiness checks PASS. Maximum Ante was 4; no Ante 5/7 checkpoint was added.
- Stage A remains incomplete pending an Ante 7 saved-and-restored checkpoint. Full results and hashes: `outputs/run_20261120_082603_stage_a_20seed_readycheck_11/STAGE_A_BATCH_REPORT.md`.

## 2026-11-20 — Stage A run 12 started

- A fresh 20-seed batch (`run_20261120_093303_stage_a_20seed_readycheck_12`) was preregistered with zero exact collisions among 282 scanned prior seeds. The previous batch's code, protocol, environment, and policy configuration are reused unchanged.
- After correcting a false-negative Windows listener-table check, live JSON-RPC health/discover/gamestate and Lovely request logs confirmed the existing RPC was healthy. Collector preflight passed at `MENU` with Red Deck / White Stake; game 1/60 started. See the run manifest and preflight evidence for hashes and provenance.

## 2026-11-20 — Stage A run 12 completed

- The frozen batch reached its 3600-second cap after the already-active game 21 ended naturally: 21 games across seven seeds (G0=7/G1=7/G2=7), all natural losses; 500 steps and 47 defeated blinds.
- Snapshot save/restore audits passed 12/12 (Ante 1=7; Ante 3=5); readiness passed 174/174. Maximum Ante was 4; no Ante 5/7 checkpoint was added. Stage A remains incomplete. Full results/hashes: `outputs/run_20261120_093303_stage_a_20seed_readycheck_12/STAGE_A_BATCH_REPORT.md`.

## 2026-11-20 — Stage A run 13 prepared

- A fresh 20-seed batch (`run_20261120_105003_stage_a_20seed_readycheck_13`) was preregistered with zero exact collisions among 302 scanned prior seed strings. Protocol, runtime, collector, policies, and budget are unchanged.
- Live RPC health/discover passed; the previous terminal game state matched run 12's final record and was returned to MENU. The run-local preflight evidence and hashes are recorded in its manifest.

## 2026-11-20 — Stage A run 13 started

- Collector preflight passed at `MENU` with live RPC health, 22 discovered methods including `play_ready`, and Red Deck / White Stake. Game 1/60 began with `G0_random_legal` on seed `SFQA2ENKFZP`; run-local manifest records the command and timestamp.

## 2026-11-20 — Stage A run 13 completed

- The unchanged batch reached its 3600-second cap after 23 games ended naturally across eight seeds (G0=8/G1=8/G2=7); all were losses. It recorded 497 environment steps and 39 defeated blinds; maximum Ante was 4.
- Snapshot save/restore audits passed 10/10 (Ante 1=8, Ante 3=2); play-readiness passed 179/179. No action, restore, RPC, or infrastructure failures. No Ante 5/7 checkpoint was added; Stage A remains incomplete for lack of a verified Ante 7 checkpoint.
- Full report and raw hashes: `outputs/run_20261120_105003_stage_a_20seed_readycheck_13/STAGE_A_BATCH_REPORT.md` and `RUN_MANIFEST.md`. No protocol, policy, or code changes.

## 2026-11-20 — Stage A run 14 prepared and started

- After run 13 reached the unchanged cap without an Ante 7 checkpoint, registered 20 fresh seeds (`System.Random(20261135)`); no exact collisions among the 322 previously scanned unique output seeds. Run 14 uses the unchanged protocol, policies, environment, and collector.
- The completed run-13 terminal state hash matched a live gamestate read, then the session was returned to MENU. Collector preflight passed at `2026-11-20T11:59:47.727270+08:00`: health `ok`, 22 discovered methods including `play_ready`, MENU, Red Deck / White Stake. Game 1/60 started under G0 on `SFQTB4VZ9E5`.
- Run manifest and raw prebatch/preflight evidence: `outputs/run_20261120_115643_stage_a_20seed_readycheck_14/`. No LLM/API requests or code changes.

## 2026-11-20 — Stage A run 14 completed

- The unchanged batch reached its 3600-second cap after 18 games ended naturally across six seeds (G0=6/G1=6/G2=6); all were losses. It recorded 521 environment steps and 49 defeated blinds; maximum Ante was 4.
- Snapshot save/restore audits passed 13/13 (Ante 1=7, Ante 3=6); play-readiness passed 173/173. No action, restore, RPC, or infrastructure failures. No Ante 5/7 checkpoint was added; Stage A remains incomplete for lack of a verified Ante 7 checkpoint.
- Full report and raw hashes: `outputs/run_20261120_115643_stage_a_20seed_readycheck_14/STAGE_A_BATCH_REPORT.md` and `RUN_MANIFEST.md`. No protocol, policy, or code changes.

## 2026-11-20 — Stage A run 15 prepared and started

- After run 14 reached the unchanged cap without an Ante 7 checkpoint, registered 20 fresh seeds (`System.Random(20261136)`); no exact collisions among 342 previously scanned unique output seeds. Run 15 uses the unchanged protocol, policies, environment, and collector.
- The completed run-14 terminal hash matched a direct live gamestate read, then the session was returned to MENU. Collector preflight passed at `2026-11-20T13:05:21.960992+08:00`: health `ok`, 22 methods including `play_ready`, MENU, Red Deck / White Stake. Game 1/60 started under G0 on `SFQCMT4G6VL`.
- Run manifest and raw prebatch/preflight evidence: `outputs/run_20261120_130306_stage_a_20seed_readycheck_15/`. No LLM/API requests or code changes.

## 2026-11-20 — Stage A run 15 completed

- The unchanged batch reached its 3600-second cap after 19 games ended naturally across seven seeds (G0=7/G1=6/G2=6); all were losses. It recorded 463 environment steps and 47 defeated-blind events; maximum Ante was 4.
- Snapshot save/restore audits passed 12/12 (Ante 1=8, Ante 3=4); play-readiness passed 172/172. No action, restore, RPC, or infrastructure failures. No Ante 5/7 checkpoint was added; Stage A remains incomplete for lack of a verified Ante 7 checkpoint.
- Full report and raw hashes: `outputs/run_20261120_130306_stage_a_20seed_readycheck_15/STAGE_A_BATCH_REPORT.md` and `RUN_MANIFEST.md`. No protocol, policy, or code changes.

## 2026-11-20 — Stage A run 16 prepared

- Registered 20 fresh seeds (`System.Random(20261137)`), with zero exact collisions among 362 unique strings scanned. Seed-list SHA-256: `DC3E35284C82A10B780948468EEB9BEE8E76B3FE7F5285696DA8975E756E4D92`.
- Reused the frozen protocol and unchanged runtime/collector/policies/readiness gate. Previous GAME_OVER hash matched run 15's final result; live RPC health and discovery passed, and the game is at MENU on Red Deck / White Stake.
- Run-local manifest/config and prebatch state evidence: `outputs/run_20261120_141002_stage_a_20seed_readycheck_16/`. No LLM/API calls or code changes.
- Collector preflight passed at `2026-11-20T14:12:19.209368+08:00` (health OK, `play_ready` discovered, MENU / Red Deck / White Stake); game 1/60 began under G0 on `SFQUWGAX3C6`. Session 44370; raw preflight preserved.

## 2026-11-20 — Stage A run 16 completed

- The unchanged batch reached its 3600-second cap; the active game ended naturally before the collector stopped. 21 games completed across seven seeds (G0=7/G1=7/G2=7), all losses; 505 environment steps, 44 defeated-blind events, maximum Ante 4.
- Snapshot save/restore audits passed 11/11 (Ante 1=8, Ante 3=3, Ante 5/7=0); play-readiness passed 188/188. No action, restore, RPC, or infrastructure errors. No Ante 5/7 checkpoint was added; Stage A remains incomplete because the Ante 7 checkpoint gate is unmet.
- Full report/raw hashes: `outputs/run_20261120_141002_stage_a_20seed_readycheck_16/STAGE_A_BATCH_REPORT.md` and `RUN_MANIFEST.md`. No protocol, policy, or code changes.

## 2026-11-20 — Stage A run 17 prepared

- Registered 20 fresh seeds (`System.Random(20261138)`), with zero exact collisions among 382 unique strings scanned. Seed-list SHA-256: `1EAF9A5A885D1AE25BADB7FC5AA621DFF42B2857DBD0D9BC26D5B1852C8FA196`.
- Reused frozen protocol, runtime, collector, policies, and readiness gate. Run 16 terminal hash matched its final raw result; live RPC health and discovery passed, and the game is at MENU on Red Deck / White Stake.
- Run-local config, manifest, and prebatch evidence: `outputs/run_20261120_151842_stage_a_20seed_readycheck_17/`. No LLM/API calls or code changes.
- Collector preflight passed at `2026-11-20T15:20:26+08:00` (health OK, `play_ready` discovered, MENU / Red Deck / White Stake); game 1/60 began under G0 on `SFQD76HCVRN`. Session 98155; raw preflight preserved.

## 2026-11-20 — Stage A run 17 completed

- The unchanged batch reached its 3600-second cap; the active game ended naturally before the collector stopped. 19 games completed (G0=7/G1=6/G2=6) across six complete seeds plus G0 on a seventh; all losses. It recorded 472 environment steps and 49 defeated-blind events; maximum Ante was 4.
- Snapshot save/restore audits passed 12/12 (Ante 1=7, Ante 3=5, Ante 5/7=0); play-readiness passed 162/162. No action, restore, RPC, or infrastructure errors. No Ante 5/7 checkpoint; Stage A remains incomplete because the Ante 7 gate is unmet.
- Full report/raw hashes: `outputs/run_20261120_151842_stage_a_20seed_readycheck_17/STAGE_A_BATCH_REPORT.md` and `RUN_MANIFEST.md`. No protocol, policy, or code changes.

## 2026-11-20 — Stage A run 18 prepared

- Registered 20 fresh seeds (`System.Random(20261139)`), with zero exact collisions among 402 unique strings scanned. Seed-list SHA-256: `806B8FB66A5459B287CCF68F6D7BF9DD56967BE8784E3688687AE6BFA5C2242A`.
- Reused the frozen protocol and unchanged runtime/collector/policies/readiness gate. Run 17 terminal hash matched its final raw record; live RPC health and discovery passed, then MENU / Red Deck / White Stake was confirmed.
- Run-local config, manifest, and prebatch evidence: `outputs/run_20261120_162139_stage_a_20seed_readycheck_18/`. No LLM/API calls or code changes.
- Collector preflight passed at `2026-11-20T16:23:13+08:00` (health OK, `play_ready` discovered, MENU / Red Deck / White Stake); game 1/60 began under G0 on `SFQWGVPTR85`. Session 54644; raw preflight preserved.

## 2026-11-20 — Stage A run 18 completed

- The unchanged batch reached its 3600-second cap; the active game ended naturally. 24 games completed across eight seeds (G0=8/G1=8/G2=8), all losses; 563 steps, 46 defeated-blind events, maximum Ante 5.
- Snapshot audits passed 13/13 (Ante 1=8, Ante 3=4, Ante 5=1, Ante 7=0); play-readiness passed 198/198. No action, restore, RPC, or infrastructure errors. G2 on seed `SFQGENXDKRV` produced a real Ante 5 checkpoint and passed save/restore verification. Ante 7 remains unverified; Stage A incomplete.
- Full report/raw hashes: `outputs/run_20261120_162139_stage_a_20seed_readycheck_18/STAGE_A_BATCH_REPORT.md` and `RUN_MANIFEST.md`. No protocol, policy, or code changes.

## 2026-11-20 — Stage A run 19 prepared

- Registered 20 fresh seeds (`System.Random(20261140)`), with zero exact collisions among 422 unique strings scanned. Seed-list SHA-256: `1CF21E065D1C44983EDA170FE80CEA9F78781AC34107C5C019779EFDBCE799DB`.
- Reused frozen protocol, runtime, collector, policies, and readiness gate. Run 18 terminal hash matched its final raw record; live RPC health/discovery passed, and the game was returned to MENU on Red Deck / White Stake.
- Run-local config, manifest, and prebatch evidence: `outputs/run_20261120_173442_stage_a_20seed_readycheck_19/`. No LLM/API calls or code changes.
- Collector preflight passed at `2026-11-20T17:36:18+08:00` (health OK, `play_ready` discovered, MENU / Red Deck / White Stake); game 1/60 began under G0 on `SFQFSLY9MNP`. Session 49858; raw preflight preserved.

## 2026-11-20 — Stage A run 19 completed

- The unchanged 3600-second cap stopped new starts after the active game ended naturally. 18/60 games completed over six seeds (G0=6/G1=6/G2=6), all natural losses; 471 environment steps, 49 defeated-blind events, maximum observed Ante 5.
- Snapshot save/restore audits passed 13/13 (Ante 1=7, Ante 3=5, Ante 5=1, Ante 7=0); play-readiness passed 159/159. G2 on seed `SFQFTHL2SC8` produced an Ante 5 checkpoint and passed restore verification. No action, restore, RPC, or infrastructure errors.
- Raw evidence hashes and batch details are recorded in `outputs/run_20261120_173442_stage_a_20seed_readycheck_19/STAGE_A_BATCH_REPORT.md`. Ante 7 remains missing; Stage A incomplete. No protocol or code changes.

## 2026-11-20 — Stage A run 20 prepared

- Registered 20 fresh seeds (`System.Random(20261141)`), with zero exact collisions among 442 unique seed strings scanned before registration. Seed-list SHA-256: `1A27EC107417103ADD9B5978F5FA9C1B3EA958AE3B5314BA89F93B9926D64179`.
- Reused the frozen protocol and unchanged runtime/collector/policies/readiness gate. Run 19's final state hash matched its raw record; menu RPC and subsequent live health/discovery/MENU checks passed. Prebatch evidence is saved in `outputs/run_20261120_184603_stage_a_20seed_readycheck_20/raw/pre_batch_state_reset.json`.
- Run-local manifest/configs are in `outputs/run_20261120_184603_stage_a_20seed_readycheck_20/`. Collector preflight passed at `2026-11-20T18:48:25+08:00` (health `ok`, `play_ready` discovered, MENU / Red Deck / White Stake); game 1/60 began under G0 (`SFQX3A6PH45`), executor session 75100. No LLM/API calls or code changes.

## 2026-11-20 — Stage A run 20 completed

- The unchanged 3600-second cap stopped new starts after the active game ended naturally. 18/60 games completed over six seeds (G0=6/G1=6/G2=6), all natural losses; 441 environment steps, 43 defeated-blind events, maximum observed Ante 4.
- Snapshot save/restore audits passed 11/11 (Ante 1=7, Ante 3=4, Ante 5=0, Ante 7=0); play-readiness passed 156/156. No action, restore, RPC, or infrastructure errors. No new Ante 5/7 checkpoint; Ante 7 remains missing.
- Full report and raw hashes: `outputs/run_20261120_184603_stage_a_20seed_readycheck_20/STAGE_A_BATCH_REPORT.md`. No protocol or code changes.

## 2026-11-20 — Stage A run 21 prepared

- Registered 20 fresh seeds (`System.Random(20261142)`), with zero exact collisions among 462 unique seed strings scanned. Seed-list SHA-256: `3C2D8A102126691B32AB3727F386AABD55A88F7E3741DAF93E15E90D7EF4F228`.
- Reused the frozen protocol and unchanged runtime/collector/policies/readiness gate. Run 20's final state hash matched its raw record; menu RPC and live health/discovery/MENU checks passed. Prebatch evidence: `outputs/run_20261120_195259_stage_a_20seed_readycheck_21/raw/pre_batch_state_reset.json`.
- Run-local manifest/configs are in `outputs/run_20261120_195259_stage_a_20seed_readycheck_21/`. Collector preflight passed at `2026-11-20T19:54:45+08:00` (health `ok`, `play_ready` discovered, MENU / Red Deck / White Stake); game 1/60 began under G0 (`SFQGCYD6FMQ`), executor session 82366. No LLM/API calls or code changes.

## 2026-11-20 — Stage A run 21 completed

- The unchanged 3600-second cap stopped new starts after the active game ended naturally. 24/60 games completed over eight seeds (G0=8/G1=8/G2=8), all natural losses; 479 environment steps, 38 defeated-blind events, maximum observed Ante 3.
- Snapshot save/restore audits passed 13/13 (Ante 1=9, Ante 3=4, Ante 5=0, Ante 7=0); play-readiness passed 174/174. No action, restore, RPC, or infrastructure errors. No Ante 5/7 checkpoint in this batch.
- Full report and raw hashes: `outputs/run_20261120_195259_stage_a_20seed_readycheck_21/STAGE_A_BATCH_REPORT.md`. Stage A remains incomplete; no protocol or code changes.

## 2026-11-20 — Stage A run 22 prepared

- Registered 20 fresh seeds (`System.Random(20261143)`), with zero exact collisions among 482 unique seed strings scanned. Seed-list SHA-256: `6EE16158FDBAD2BF9B05582C50AA998BB2C9C94E6892B9577ADA960203CAEE2F`.
- Reused the frozen protocol and unchanged runtime/collector/policies/readiness gate. Run 21's final state hash matched its raw record; menu RPC and live health/discovery/MENU checks passed. Prebatch evidence: `outputs/run_20261120_210405_stage_a_20seed_readycheck_22/raw/pre_batch_state_reset.json`.
- Run-local manifest/configs are in `outputs/run_20261120_210405_stage_a_20seed_readycheck_22/`. Collector preflight passed at `2026-11-20T21:05:57+08:00` (health `ok`, `play_ready` discovered, MENU / Red Deck / White Stake); game 1/60 began under G0 (`SFQZNMJL9Y5`), executor session 98833. No LLM/API calls or code changes.

## 2026-11-20 — Stage A run 22 completed

- The unchanged 3600-second cap stopped new starts after the active game ended naturally. 15/60 games completed over five seeds (G0=5/G1=5/G2=5), all natural losses; 430 environment steps, 41 defeated-blind events, maximum observed Ante 5.
- Snapshot save/restore audits passed 9/9 (Ante 1=5, Ante 3=3, Ante 5=1, Ante 7=0); play-readiness passed 146/146. G2 on `SFQRQYS3L2J` produced a new verified Ante 5 checkpoint. No action, restore, RPC, or infrastructure errors.
- Full report and raw hashes: `outputs/run_20261120_210405_stage_a_20seed_readycheck_22/STAGE_A_BATCH_REPORT.md`. Ante 7 remains missing; Stage A incomplete. No protocol or code changes.

## 2026-11-20 — Stage A run 23 prepared

- Registered 20 fresh seeds (`System.Random(20261144)`), with zero exact collisions among 502 unique seed strings scanned. Seed-list SHA-256: `C4A8AB3834A8323D1D637D54F6317EEB33E385FAA0F5E01712AD561335C91D1A`.
- Reused the frozen protocol and unchanged runtime/collector/policies/readiness gate. Run 22's final state hash matched its raw record; menu RPC and live health/discovery/MENU checks passed. Prebatch evidence: `outputs/run_20261120_220934_stage_a_20seed_readycheck_23/raw/pre_batch_state_reset.json`.
- Run-local manifest/configs are in `outputs/run_20261120_220934_stage_a_20seed_readycheck_23/`. Collector preflight passed at `2026-11-20T22:11:20+08:00` (health `ok`, `play_ready` discovered, MENU / Red Deck / White Stake); game 1/60 began under G0 (`SFQHYCS46FN`), executor session 64259. No LLM/API calls or code changes.

## 2026-11-21 — Stage A run 26 completed

- Run 26 (`run_20261121_014123_stage_a_20seed_readycheck_26`) completed 15/60 natural games across five full seeds before the 3600-second cap; all were losses. Total 472 environment steps and 44 defeated-blind events; G2 reached maximum Ante 5.
- Snapshot save/restore audits passed 10/10 (Ante 1=7, Ante 3=3, Ante 5=1, Ante 7=0); play-readiness passed 150/150. No collector action/restore errors or truncated games. A single concurrent read-only health probe timed out while RPC was busy; listener/active collector connection remained present and the run completed normally.
- Stage A remains incomplete because no Ante 7 checkpoint was captured and restored. Full report, raw hashes and per-seed outcomes: `outputs/run_20261121_014123_stage_a_20seed_readycheck_26/STAGE_A_BATCH_REPORT.md`. No protocol or policy changes.

## 2026-11-21 — Stage A run 27 prepared

- Registered 20 fresh seeds with `System.Random(20261148)`; zero exact collisions among 582 unique seed strings scanned before registration. Seed-list SHA-256: `535B7071CEFBB6AB4C2C142D3D0639770C281ABB84401BA9B3C33B0576485094`.
- Reused frozen protocol, runtime, collector, three rule policies, and play-readiness/checkpoint gates. Run 26's final GAME_OVER hash matched direct live state; RPC health and discovery passed, then `menu` was verified at MENU / Red Deck / White Stake. Evidence: `outputs/run_20261121_025207_stage_a_20seed_readycheck_27/raw/pre_batch_state_reset.json`.
- Run 27 is prepared; collector preflight and first game have not yet begun. No LLM/API calls or protocol/policy changes.
- Collector preflight passed at `2026-11-21T02:54:39+08:00` (RPC health OK, `play_ready` discovered, MENU / Red Deck / White Stake); game 1/60 started under G0 with `SFQL56MUK9N`, Python PID 46308 / session 88003. No protocol or policy changes.
- Run 27 completed 21/60 natural losses across seven seeds at the unchanged 3600-second cap. Readiness 161/161 PASS; snapshot restore 11/11 PASS (Ante 1=7, Ante 3=4), no Ante 5/7. Maximum observed Ante 3. Stage A remains incomplete. Full report: `outputs/run_20261121_025207_stage_a_20seed_readycheck_27/STAGE_A_BATCH_REPORT.md`.

## 2026-11-21 — Stage A run 28 prepared

- Registered 20 fresh seeds with `System.Random(20261149)`; zero exact collisions among 602 unique recorded seed strings scanned before registration. Seed-list SHA-256: `352138FAD6CDC34824B6BE2DD0C02C38B2B7FC730C646E0EC9A4AAB16A1D6B2F`.
- Reused frozen protocol/runtime/collector/policies/readiness gate. Run 27's final GAME_OVER hash matched direct live state; RPC health/discovery passed, and `menu` was verified at MENU / Red Deck / White Stake. Evidence: `outputs/run_20261121_035835_stage_a_20seed_readycheck_28/raw/pre_batch_state_reset.json`.
- Run 28 is prepared; collector preflight and first game not yet started. No LLM/API calls or protocol/policy changes.
- Collector preflight passed at `2026-11-21T04:00:18+08:00` (RPC health OK, `play_ready` discovered, MENU / Red Deck / White Stake); game 1/60 started under G0 with `SFQ5EUTBJP6`, Python PID 50792 / session 47965. No protocol or policy changes.
- Run 28 completed 18/60 natural losses across six seeds at the unchanged 3600-second cap. Readiness 181/181 PASS; snapshot restore 12/12 PASS (G1 Ante 1=2; G2 Ante 1=6, Ante 3=4). Maximum observed Ante 4; no Ante 5/7 checkpoint. Stage A remains incomplete. Full report: `outputs/run_20261121_035835_stage_a_20seed_readycheck_28/STAGE_A_BATCH_REPORT.md`.

## 2026-11-21 — Stage A run 29 prepared

- Registered 20 fresh seeds with `System.Random(20261150)`; zero exact collisions among 622 unique recorded seed strings scanned before registration. Seed-list SHA-256: `933973B9A075A077BE6736C35ECA4E556939E7F46FA8F53944B207FD0B770489`.
- Reused the frozen runtime/protocol/collector/policies/readiness gate. Run 28's final GAME_OVER hash matched direct live state; RPC health/discovery passed, then `menu` was verified at MENU / Red Deck / White Stake. Evidence: `outputs/run_20261121_051420_stage_a_20seed_readycheck_29/raw/pre_batch_state_reset.json`.
- Run 29 is prepared; collector preflight and first game not yet started. No LLM/API calls or protocol/policy changes.
- Collector preflight passed at `2026-11-21T05:16:52+08:00` (RPC health OK, `play_ready` discovered, MENU / Red Deck / White Stake); game 1/60 started under G0 with `SFQNQJ3TC6M`, Python PID 42052 / session 83783. No protocol or policy changes.
- Run 29 stopped at the frozen 3600-second cap at `2026-11-21T06:16:59+08:00`, after the active game ended naturally. It completed 17/60 natural losses (five full seeds plus G0/G1 for seed 6), 429 environment steps, and 40 defeated-blind events. Readiness checks 148/148 PASS; checkpoint save/restore audits 10/10 PASS. G2 max Ante 4; no Ante 5/7 checkpoint. Stage A remains incomplete; report and raw hashes are in `outputs/run_20261121_051420_stage_a_20seed_readycheck_29/STAGE_A_BATCH_REPORT.md` and `RUN_MANIFEST.md`.

## 2026-11-21 — Stage A run 30 prepared

- Registered 20 fresh seeds with `System.Random(20261151)`; zero exact collisions among 642 unique recorded seed strings scanned before registration. Seed-list SHA-256: `638B03CEBDDFDDC9D6424872BF75B56890D8062C67292B8F5F4C3688A55900FD`.
- Reused frozen protocol/runtime/collector/policies/readiness gate from run 29. The previous batch ended at its cap without Ante 7; no research protocol or policy changes.
- Live reset/preflight verified MENU / Red Deck / White Stake, RPC health OK, and `play_ready` among 22 discovered methods. The first preparation attempt performed the menu reset but stopped at the helper's intentional no-overwrite guard; after clearing only two copied template JSON files in the new run directory, a fresh live check confirmed the menu and preparation completed. Evidence: `outputs/run_20261121_062100_stage_a_20seed_readycheck_30/raw/pre_batch_state_reset.json`.
- Collector preflight passed at `2026-11-21T06:22:58+08:00` (RPC health OK, `play_ready` registered, MENU / Red Deck / White Stake); run 30 started game 1/60 under G0 with seed `SFQ6Y9A78K3`, Python PID 44100 / execution session 49179. No LLM/API calls.
- Run 30 stopped at the frozen 3600-second cap at `2026-11-21T07:25:35+08:00` after the active G2 game ended naturally. It completed 15/60 natural losses across five complete seeds, 441 environment steps, and 41 defeated-blind events. Readiness checks 152/152 PASS; checkpoint save/restore audits 10/10 PASS. G2 max Ante 4; no Ante 5/7 checkpoint. Stage A remains incomplete; report and raw hashes are in `outputs/run_20261121_062100_stage_a_20seed_readycheck_30/STAGE_A_BATCH_REPORT.md` and `RUN_MANIFEST.md`.

## 2026-11-21 — Stage A run 31 started

- Registered 20 fresh seeds with `System.Random(20261152)`; zero exact collisions among 662 unique recorded seed strings scanned before registration. Seed-list SHA-256: `B53B56B513073FE8F3E4EA3AF8C2B417B9A6E6E25CCEBF7BF0BDD4A6D3ECA9DF`.
- Reused frozen protocol/runtime/collector/policies/readiness gate from run 30. The previous batch ended at its cap without Ante 7; no research protocol or policy changes.
- Prebatch live state matched run 30's final GAME_OVER hash; RPC health/discovery passed and `menu` was verified at MENU / Red Deck / White Stake. Evidence: `outputs/run_20261121_072700_stage_a_20seed_readycheck_31/raw/pre_batch_state_reset.json`.
- Collector preflight passed at `2026-11-21T07:29:34+08:00` (RPC health OK, `play_ready` registered, MENU / Red Deck / White Stake); run 31 started game 1/60 under G0 with seed `SFQPAYHQ62M`, Python PID 17568 / execution session 63473. No LLM/API calls.
- Run 31 stopped at the frozen 3600-second cap at `2026-11-21T08:30:02+08:00` after the active G0 game ended naturally. It completed 19/60 natural losses (six full seeds plus G0 for seed 7), 429 environment steps, and 37 defeated-blind events. Readiness checks 152/152 PASS; checkpoint save/restore audits 10/10 PASS. G2 max Ante 4; no Ante 5/7 checkpoint. Stage A remains incomplete; report and raw hashes are in `outputs/run_20261121_072700_stage_a_20seed_readycheck_31/STAGE_A_BATCH_REPORT.md` and `RUN_MANIFEST.md`.

## 2026-11-21 — Stage A run 32 started

- Registered 20 fresh seeds with `System.Random(20261153)`; zero exact collisions among 682 unique recorded seed strings scanned before registration. Seed-list SHA-256: `D23FAE6E9B7602FC0D1E65F45DBBE9482A7DC0C1FF8C89EA0CB6781CD9F44B36`.
- Reused frozen protocol/runtime/collector/policies/readiness gate from run 31. The previous batch ended at its cap without Ante 7; no research protocol or policy changes.
- Prebatch live state matched run 31's final GAME_OVER hash; RPC health/discovery passed and `menu` was verified at MENU / Red Deck / White Stake. Evidence: `outputs/run_20261121_083100_stage_a_20seed_readycheck_32/raw/pre_batch_state_reset.json`.
- Collector preflight passed at `2026-11-21T08:32:25+08:00` (RPC health OK, `play_ready` registered, MENU / Red Deck / White Stake); run 32 started game 1/60 under G0 with seed `SFQ8KNQ4YF6`, Python PID 46984 / execution session 50553. No LLM/API calls.
- Run 32 stopped at the frozen 3600-second cap at `2026-11-21T09:37:34+08:00` after the active G2 game ended naturally. It completed 18/60 natural losses across six complete seeds, 453 environment steps, and 40 defeated-blind events. Readiness checks 158/158 PASS; checkpoint save/restore audits 11/11 PASS. G2 max Ante 4; no Ante 5/7 checkpoint. Stage A remains incomplete; report and raw hashes are in `outputs/run_20261121_083100_stage_a_20seed_readycheck_32/STAGE_A_BATCH_REPORT.md` and `RUN_MANIFEST.md`.

## 2026-11-21 — Stage A run 33 started

- Registered 20 fresh seeds with `System.Random(20261154)`; zero exact collisions among 702 unique recorded seed strings scanned before registration. Seed-list SHA-256: `859F98E247C0DD1126F90D3035268BB7CCF5C46D90B2E789166C68E6E0269A93`.
- Reused frozen protocol/runtime/collector/policies/readiness gate from run 32. The previous batch ended at its cap without Ante 7; no research protocol or policy changes.
- Prebatch live state matched run 32's final GAME_OVER hash; RPC health/discovery passed and `menu` was verified at MENU / Red Deck / White Stake. Evidence: `outputs/run_20261121_094000_stage_a_20seed_readycheck_33/raw/pre_batch_state_reset.json`.
- Collector preflight passed at `2026-11-21T09:39:52+08:00` (RPC health OK, `play_ready` registered, MENU / Red Deck / White Stake); run 33 started game 1/60 under G0 with seed `SFQRWCXKVZM`, Python PID 41404 / execution session 14689. No LLM/API calls.
- Run 33 stopped at the frozen 3600-second cap at `2026-11-21T10:51:34+08:00` after the active G2 game ended naturally. It completed 18/60 natural losses across six complete seeds, 507 environment steps, and 46 defeated-blind events. Readiness checks 168/168 PASS; checkpoint save/restore audits 10/10 PASS. G2 max Ante 4; no Ante 5/7 checkpoint. Stage A remains incomplete; report and raw hashes are in `outputs/run_20261121_094000_stage_a_20seed_readycheck_33/STAGE_A_BATCH_REPORT.md` and `RUN_MANIFEST.md`.

## 2026-11-21 — Stage A run 34 started

- Registered 20 fresh seeds with `System.Random(20261155)`; zero exact collisions among 722 unique recorded seed strings scanned before registration. Seed-list SHA-256: `563600DF0F66AC4D12B9AA3D901F2E21D130F9C440B09F4E91FD9A5D0B0EFC9C`.
- Reused frozen protocol/runtime/collector/policies/readiness gate from run 33. The previous batch ended at its cap without Ante 7; no research protocol or policy changes.
- Prebatch live state matched run 33's final GAME_OVER hash; RPC health/discovery passed and `menu` was verified at MENU / Red Deck / White Stake. Evidence: `outputs/run_20261121_105300_stage_a_20seed_readycheck_34/raw/pre_batch_state_reset.json`.
- Collector preflight passed at `2026-11-21T10:55:05+08:00` (RPC health OK, `play_ready` registered, MENU / Red Deck / White Stake); run 34 started game 1/60 under G0 with seed `SFQ96Z3XNC5`, Python PID 5268 / execution session 34819. No LLM/API calls.
# 2026-11-22 — Stage A run 51 completed

- Run `run_20261122_061117_stage_a_20seed_readycheck_51` stopped at its frozen 3600-second cap after the active G0 game ended naturally. Completed 19/60 attempts (six shared seeds × three policies, plus G0 on seed 7); all were natural losses, with 440 environment steps and 38 defeated-blind events.
- Readiness checks 151/151 PASS; checkpoint restore audits 10/10 PASS. G2 reached trace Ante 4 at most; no Ante 5/7 restored shop checkpoint. Stage A remains incomplete; Stage B not started. No protocol/policy/source changes and no LLM/API calls.
- Report and raw provenance: `outputs/run_20261122_061117_stage_a_20seed_readycheck_51/STAGE_A_BATCH_REPORT.md` and `RUN_MANIFEST.md`.

# 2026-11-22 — Stage A run 52 started

- Run `run_20261122_071612_stage_a_20seed_readycheck_52` registered 20 fresh seeds with `System.Random(20261173)`; 0 collisions among 1082 unique recorded identifiers scanned. Seed-list SHA-256: `3510DE6EFC716BDFF192E1175F57802CDB3020CAB8CDCC527990D6784C0A6E73`.
- Run 51 is archived as partial: 19/60 natural losses, 440 steps, 38 defeated-blind events; readiness 151/151 and restore audits 10/10 PASS; G2 max trace Ante 4, no Ante 5/7 checkpoint.
- Run 52 reuses frozen protocol, environment, and policies. Prebatch GAME_OVER hash matched run 51, reset to MENU / RED / WHITE; collector preflight passed at 07:18:10 with RPC health and `play_ready`. Game 1/60 started. No LLM/API calls.

# 2026-11-22 — Stage A run 52 completed

- Run `run_20261122_071612_stage_a_20seed_readycheck_52` stopped at its frozen 3600-second cap after the active G1 game ended naturally. Completed 17/60 attempts (five shared seeds × three policies, plus G0/G1 on seed 6); all were natural losses, with 439 environment steps and 39 defeated-blind events.
- Readiness checks 146/146 PASS; checkpoint restore audits 10/10 PASS. G2 reached trace Ante 4 at most; no Ante 5/7 restored shop checkpoint. Stage A remains incomplete; Stage B not started. No protocol/policy/source changes and no LLM/API calls.
- Report and raw provenance: `outputs/run_20261122_071612_stage_a_20seed_readycheck_52/STAGE_A_BATCH_REPORT.md` and `RUN_MANIFEST.md`.

# 2026-11-22 — Stage A run 53 started

- Run `run_20261122_082143_stage_a_20seed_readycheck_53` registered 20 fresh seeds with `System.Random(20261174)`; 0 collisions among 1102 unique recorded identifiers scanned. Seed-list SHA-256: `5AD75B17C196CD5D59F9F5ADE2CF4C4B716B01ADB0830937886BF435AFD113A5`.
- Run 52 is archived as partial: 17/60 natural losses, 439 steps, 39 defeated-blind events; readiness 146/146 and restore audits 10/10 PASS; G2 max trace Ante 4, no Ante 5/7 checkpoint.
- Run 53 reuses frozen protocol, environment, and policies. Prebatch GAME_OVER hash matched run 52, reset to MENU / RED / WHITE; collector preflight passed at 08:23:14 with RPC health and `play_ready`. Game 1/60 started. No LLM/API calls.

# 2026-11-22 — Stage A run 53 completed

- Run `run_20261122_082143_stage_a_20seed_readycheck_53` stopped between games at its frozen 3600-second cap. Completed 15/60 attempts (five shared seeds × three policies); all were natural losses, with 422 environment steps and 43 defeated-blind events.
- Readiness checks 148/148 PASS; checkpoint restore audits 11/11 PASS. G2 reached trace Ante 4 at most; no Ante 5/7 restored shop checkpoint. Stage A remains incomplete; Stage B not started. No protocol/policy/source changes and no LLM/API calls.
- Report and raw provenance: `outputs/run_20261122_082143_stage_a_20seed_readycheck_53/STAGE_A_BATCH_REPORT.md` and `RUN_MANIFEST.md`.

# 2026-11-22 — Stage A run 54 started

- Run `run_20261122_092443_stage_a_20seed_readycheck_54` registered 20 fresh seeds with `System.Random(20261175)`; 0 collisions among 1122 unique recorded identifiers scanned. Seed-list SHA-256: `6AEC8A06710FC5A4ED9BAA9143152C47A7B25C12BC5D0647164DD543355F44F6`.
- Run 53 is archived as partial: 15/60 natural losses, 422 steps, 43 defeated-blind events; readiness 148/148 and restore audits 11/11 PASS; G2 max trace Ante 4, no Ante 5/7 checkpoint.
- Run 54 reuses frozen protocol, environment, and policies. Prebatch GAME_OVER hash matched run 53, reset to MENU / RED / WHITE; collector preflight passed at 09:27:38 with RPC health and `play_ready`. Game 1/60 started. No LLM/API calls.

# 2026-11-22 — Stage A run 54 completed

- Run `run_20261122_092443_stage_a_20seed_readycheck_54` stopped after its frozen 3600-second cap and natural completion of the active G2 game. Completed 12/60 attempts (four shared seeds × three policies); all were natural losses, with 427 environment steps and 44 defeated-blind events.
- Readiness checks 143/143 PASS; checkpoint restore audits 11/11 PASS. First real Ante 5 shop checkpoint was saved/restored successfully; no Ante 7 checkpoint. Stage A remains incomplete; Stage B not started. No protocol/policy/source changes and no LLM/API calls.
- Report and raw provenance: `outputs/run_20261122_092443_stage_a_20seed_readycheck_54/STAGE_A_BATCH_REPORT.md` and `RUN_MANIFEST.md`.

# 2026-11-22 — Stage A run 55 started

- Run `run_20261122_102933_stage_a_20seed_readycheck_55` registered 20 fresh seeds with `System.Random(20261176)`; 0 collisions among 1142 unique recorded identifiers scanned. Seed-list SHA-256: `E4969FE82BD0AB871754E1DAA2756DD517B4B033D07615D12D80BF113C125B7A`.
- Run 54 is archived as partial: 12/60 natural losses, 427 steps, 44 defeated-blind events; readiness 143/143 and restore audits 11/11 PASS; G2 obtained one restored Ante 5 checkpoint, no Ante 7.
- Run 55 reuses frozen protocol, environment, and policies. Prebatch GAME_OVER hash matched run 54, reset to MENU / RED / WHITE; collector preflight passed at 10:30:44 with RPC health and `play_ready`. Game 1/60 started. No LLM/API calls.

# 2026-11-22 — Stage A run 55 completed

- Run `run_20261122_102933_stage_a_20seed_readycheck_55` stopped between games at its frozen 3600-second cap. Completed 18/60 attempts (six shared seeds × three policies); all were natural losses, with 436 environment steps and 39 defeated-blind events.
- Readiness checks 149/149 PASS; checkpoint restore audits 11/11 PASS. G2 captured/restored one Ante 5 shop checkpoint (a second such independent seed beyond run 54); no Ante 7 checkpoint. Stage A remains incomplete; Stage B not started. No protocol/policy/source changes and no LLM/API calls.
- Report and raw provenance: `outputs/run_20261122_102933_stage_a_20seed_readycheck_55/STAGE_A_BATCH_REPORT.md` and `RUN_MANIFEST.md`.

# 2026-11-22 — Stage A run 56 started

- Run `run_20261122_113238_stage_a_20seed_readycheck_56` registered 20 fresh seeds with `System.Random(20261177)`; 0 collisions among 1162 unique recorded identifiers scanned. Seed-list SHA-256: `250AA33A31FA855682C95D6AD2182FCC21B2D6638CEA22A3EB1F03C258299C32`.
- Run 55 is archived as partial: 18/60 natural losses, 436 steps, 39 defeated-blind events; readiness 149/149 and restore audits 11/11 PASS; G2 obtained one restored Ante 5 checkpoint, no Ante 7.
- Run 56 reuses frozen protocol, environment, and policies. Prebatch GAME_OVER hash matched run 55, reset to MENU / RED / WHITE; collector preflight passed at 11:33:47 with RPC health and `play_ready`. Game 1/60 started. No LLM/API calls.

# 2026-11-22 — Stage A run 56 completed

- Run `run_20261122_113238_stage_a_20seed_readycheck_56` stopped at its unchanged 3600-second cap after game 17 completed naturally. Completed 17/60 attempts (five full seeds plus G0/G1 on the sixth); all 17 were natural losses, totaling 431 environment steps and 42 defeated-blind events.
- Readiness 148/148 PASS; snapshot restore audits 9/9 PASS. G2 reached trace Ante 4 at most and produced no Ante 5/7 checkpoint. No truncations or infrastructure failures. Stage A incomplete; Stage B not started. No protocol/policy/source changes and no LLM/API calls.
- Report and raw provenance: `outputs/run_20261122_113238_stage_a_20seed_readycheck_56/STAGE_A_BATCH_REPORT.md` and `RUN_MANIFEST.md`.

# 2026-11-22 — Stage A run 57 started

- Run `run_20261122_123500_stage_a_20seed_readycheck_57` registered 20 fresh seeds with `System.Random(20261178)`; 0 collisions among 1182 recorded unique seed strings scanned. Seed-list SHA-256: `AFD0F7F5F58D127801932B3E0AE677E093C3507FA213BECD85800BB416310856`.
- Run 56 is archived as partial: 17/60 natural losses, 431 steps, 42 defeated-blind events; readiness 148/148 and restore audits 9/9 PASS; G2 max trace Ante 4, no Ante 5/7 checkpoint.
- Run 57 reuses frozen protocol, environment, and policies. Prebatch GAME_OVER hash matched run 56, reset to MENU / RED / WHITE; collector preflight passed at `2026-11-22T04:39:15.104953+00:00` with RPC health and `play_ready`. Game 1/60 started under G0. No LLM/API calls.

# 2026-11-22 — Stage A run 58 started

- Run `run_20261122_134708_stage_a_20seed_readycheck_58` registered 20 fresh seeds with `System.Random(20261179)`; 0 collisions among 1202 recorded unique seed strings scanned. Seed-list SHA-256: `5E93E87B624CC34C8DD8942019EAAE739CFF2B6CCB6E096B1C3FDB3093D6914B`.
- Run 57 is archived as partial: 18/60 natural losses, 466 steps, 43 defeated-blind events; readiness 167/167 and restore audits 11/11 PASS; G2 max trace Ante 4, no Ante 5/7 checkpoint.
- Run 58 reuses frozen protocol, environment, and policies. Prebatch GAME_OVER hash matched run 57, reset to MENU / RED / WHITE; collector preflight passed at `2026-11-22T05:48:48.554790+00:00` with RPC health and `play_ready`. Game 1/60 started under G0. No LLM/API calls.

# 2026-11-22 — Stage A run 58 completed

- Run `run_20261122_134708_stage_a_20seed_readycheck_58` stopped at its unchanged 3600-second cap after game 18 completed naturally. Completed 18/60 attempts (six complete seeds); all were natural losses, totaling 469 environment steps and 45 defeated-blind events.
- Readiness 160/160 PASS; snapshot restore audits 11/11 PASS, including a newly verified Ante 5 shop checkpoint on seed `SFQHMW2UT3N`. G2 reached trace Ante 5 at most; no Ante 7 checkpoint. No truncations or infrastructure failures. Stage A incomplete; Stage B not started. No protocol/policy/source changes and no LLM/API calls.
- Report and raw provenance: `outputs/run_20261122_134708_stage_a_20seed_readycheck_58/STAGE_A_BATCH_REPORT.md` and `RUN_MANIFEST.md`.

# 2026-11-22 — Stage A run 59 started

- Run `run_20261122_145749_stage_a_20seed_readycheck_59` registered 20 fresh seeds with `System.Random(20261180)`; 0 collisions among 1222 recorded unique seed strings scanned. Seed-list SHA-256: `D335378AC7CA7488502A3B26F110D0F33B2192F3331CB9B19B38D5D07314AB4A`.
- Run 58 is archived as partial: 18/60 natural losses, 469 steps, 45 defeated-blind events; readiness 160/160 and restore audits 11/11 PASS; G2 obtained one restored Ante 5 checkpoint, no Ante 7.
- Run 59 reuses frozen protocol, environment, and policies. Prebatch GAME_OVER hash matched run 58, reset to MENU / RED / WHITE; collector preflight passed at `2026-11-22T06:59:32.424869+00:00` with RPC health and `play_ready`. Game 1/60 started under G0. No LLM/API calls.

# 2026-11-22 — Stage A run 59 completed

- Run `run_20261122_145749_stage_a_20seed_readycheck_59` stopped at its unchanged 3600-second cap after game 18 completed naturally. Completed 18/60 attempts (six complete seeds); all were natural losses, totaling 472 environment steps and 42 defeated-blind events.
- Readiness 165/165 PASS; snapshot restore audits 10/10 PASS. G2 reached trace Ante 4 at most; no Ante 5/7 checkpoint. No truncations or infrastructure failures. Stage A incomplete; Stage B not started. No protocol/policy/source changes and no LLM/API calls.
- Report and raw provenance: `outputs/run_20261122_145749_stage_a_20seed_readycheck_59/STAGE_A_BATCH_REPORT.md` and `RUN_MANIFEST.md`.

# 2026-11-22 — Stage A run 60 started

- Run `run_20261122_160647_stage_a_20seed_readycheck_60` registered 20 fresh seeds with `System.Random(20261181)`; 0 collisions among 1242 recorded unique seed strings scanned. Seed-list SHA-256: `02946C1F611580D271D8370CD817A95FDDDE8387F372C8B27B123A150267E7EF`.
- Run 59 is archived as partial: 18/60 natural losses, 472 steps, 42 defeated-blind events; readiness 165/165 and restore audits 10/10 PASS; G2 max trace Ante 4, no Ante 5/7 checkpoint.
- Run 60 reuses frozen protocol, environment, and policies. Prebatch GAME_OVER hash matched run 59, reset to MENU / RED / WHITE; collector preflight passed at `2026-11-22T08:08:07.903518+00:00` with RPC health and `play_ready`. Game 1/60 started under G0. No LLM/API calls.

# 2026-11-22 — Stage A run 60 completed

- Run `run_20261122_160647_stage_a_20seed_readycheck_60` stopped at its unchanged 3600-second cap after game 17 completed naturally. Completed 17/60 attempts (five complete seeds plus G0/G1 on the sixth); all were natural losses, totaling 422 environment steps and 39 defeated-blind events.
- Readiness 147/147 PASS; snapshot restore audits 9/9 PASS. G2 reached trace Ante 4 at most; no Ante 5/7 checkpoint. No truncations or infrastructure failures. Stage A incomplete; Stage B not started. No protocol/policy/source changes and no LLM/API calls.
- Report and raw provenance: `outputs/run_20261122_160647_stage_a_20seed_readycheck_60/STAGE_A_BATCH_REPORT.md` and `RUN_MANIFEST.md`.

# 2026-11-23 — Stage A run 61 started

- Run `run_20261123_155736_stage_a_20seed_readycheck_61` registered 20 fresh seeds with `System.Random(20261182)`; 0 collisions among 1262 recorded unique seed strings scanned. Seed-list SHA-256: `AF8476579245B76857BF2A363E9CCD8BDB26BC1B1F00D46F01D4980E1A6835F8`.
- Run 60 is archived as partial: 17/60 natural losses, 422 steps, 39 defeated-blind events; readiness 147/147 and restore audits 9/9 PASS; G2 max trace Ante 4, no Ante 5/7 checkpoint.
- Run 61 reuses frozen protocol, environment, and policies. Prebatch GAME_OVER hash matched run 60, reset to MENU / RED / WHITE; collector preflight passed at `2026-11-23T07:58:45.816298+00:00` with RPC health and `play_ready`. Game 1/60 started under G0. No LLM/API calls.

# 2026-11-23 — Stage A run 61 completed (partial batch)

- Run `run_20261123_155736_stage_a_20seed_readycheck_61` stopped at its unchanged 3600-second cap after game 18 completed naturally. All 18 attempts were natural losses (six complete seeds), 448 environment steps, 42 defeated-blind events; no truncations or recorded errors.
- Readiness 150/150 PASS; snapshot restore audits 10/10 PASS. G2 reached trace Ante 4 and four verified restorable Ante 3 shop checkpoints; no Ante 5/7 checkpoint. Stage A remains incomplete; Stage B not started. No protocol/policy/source changes and no LLM/API calls.
- Raw data hashes and per-policy summary: `outputs/run_20261123_155736_stage_a_20seed_readycheck_61/STAGE_A_BATCH_REPORT.md` and `RUN_MANIFEST.md`.

# 2026-11-23 — Stage A run 62 started

- Run `run_20261123_170429_stage_a_20seed_readycheck_62` registered 20 fresh seeds with `System.Random(20261183)`; 0 collisions among 1282 recorded unique seed strings scanned. Seed-list SHA-256: `A7C7C6D7BC197EA22BD850EC16DAFEBECE5C7C6670D9E3A88815EF7539D83743`.
- Run 61 is archived as partial: 18/60 natural losses, 448 steps, 42 defeated-blind events; readiness 150/150 and restore audits 10/10 PASS; G2 max trace Ante 4 and no Ante 5/7 checkpoint.
- Run 62 reuses frozen protocol, environment, and policies. Prebatch GAME_OVER hash matched run 61, reset to MENU / RED / WHITE; collector preflight passed at `2026-11-23T09:05:45+00:00` with RPC health and `play_ready`. Game 1/60 started under G0. No LLM/API calls.

# 2026-11-23 — Stage A run 62 completed (partial batch)

- Run `run_20261123_170429_stage_a_20seed_readycheck_62` stopped at its unchanged 3600-second cap after game 15 completed naturally. All 15 attempts were natural losses (five complete seeds), 458 environment steps, 44 defeated-blind events; no truncations or recorded errors.
- Readiness 152/152 PASS; snapshot restore audits 10/10 PASS. G2 reached trace Ante 4 and three verified restorable Ante 3 shop checkpoints; no Ante 5/7 checkpoint. Stage A remains incomplete; Stage B not started. No protocol/policy/source changes and no LLM/API calls.
- Raw data hashes and per-policy summary: `outputs/run_20261123_170429_stage_a_20seed_readycheck_62/STAGE_A_BATCH_REPORT.md` and `RUN_MANIFEST.md`.

# 2026-11-23 — Stage A run 63 started

- Run `run_20261123_181001_stage_a_20seed_readycheck_63` registered 20 fresh seeds with `System.Random(20261184)`; 0 collisions among 1302 recorded unique seed strings scanned. Seed-list SHA-256: `55CB63739194BBC372E31E8B1632301E0B66B58DB0A3B972BC0B380ADC6239B2`.
- Run 62 is archived as partial: 15/60 natural losses, 458 steps, 44 defeated-blind events; readiness 152/152 and restore audits 10/10 PASS; G2 max trace Ante 4 and no Ante 5/7 checkpoint.
- Run 63 reuses frozen protocol, environment, and policies. Prebatch GAME_OVER hash matched run 62, reset to MENU / RED / WHITE; collector preflight passed at `2026-11-23T10:11:25+00:00` with RPC health and `play_ready`. Game 1/60 started under G0. No LLM/API calls.

# 2026-11-23 — Stage A run 63 completed (partial batch)

- Run `run_20261123_181001_stage_a_20seed_readycheck_63` stopped at its unchanged 3600-second cap after game 15 completed naturally. All 15 attempts were natural losses (five complete seeds), 414 environment steps, 45 defeated-blind events; no truncations or recorded errors.
- Readiness 148/148 PASS; snapshot restore audits 10/10 PASS. G2 reached trace Ante 4 and four verified restorable Ante 3 shop checkpoints; no Ante 5/7 checkpoint. Stage A remains incomplete; Stage B not started. No protocol/policy/source changes and no LLM/API calls.
- Raw data hashes and per-policy summary: `outputs/run_20261123_181001_stage_a_20seed_readycheck_63/STAGE_A_BATCH_REPORT.md` and `RUN_MANIFEST.md`.

# 2026-11-23 — Stage A run 64 started

- Run `run_20261123_191416_stage_a_20seed_readycheck_64` registered 20 fresh seeds with `System.Random(20261185)`; 0 collisions among 1322 recorded unique seed strings scanned. Seed-list SHA-256: `B14817D4F8146EE0D3C671F54BD2AFD710E7A2C268D35E4B9027CAC65EA1936F`.
- Run 63 is archived as partial: 15/60 natural losses, 414 steps, 45 defeated-blind events; readiness 148/148 and restore audits 10/10 PASS; G2 max trace Ante 4 and no Ante 5/7 checkpoint.
- Run 64 reuses frozen protocol, environment, and policies. Prebatch GAME_OVER hash matched run 63, reset to MENU / RED / WHITE; collector preflight passed at `2026-11-23T11:15:28+00:00` with RPC health and `play_ready`. Game 1/60 started under G0. No LLM/API calls.

# 2026-11-23 — Stage A run 64 completed (partial batch)

- Run `run_20261123_191416_stage_a_20seed_readycheck_64` stopped at its unchanged 3600-second cap after game 15 completed naturally. All 15 attempts were natural losses (five complete seeds), 409 environment steps, 40 defeated-blind events; no truncations or recorded errors.
- Readiness 133/133 PASS; snapshot restore audits 10/10 PASS. G2 reached and restored an Ante 5 shop checkpoint; no Ante 7 checkpoint. Stage A remains incomplete; Stage B not started. No protocol/policy/source changes and no LLM/API calls.
- Raw data hashes and per-policy summary: `outputs/run_20261123_191416_stage_a_20seed_readycheck_64/STAGE_A_BATCH_REPORT.md` and `RUN_MANIFEST.md`.

# 2026-11-23 — Stage A run 65 started

- Run `run_20261123_201921_stage_a_20seed_readycheck_65` registered 20 fresh seeds with `System.Random(20261186)`; 0 collisions among 1342 recorded unique seed strings scanned. Seed-list SHA-256: `744F3B8DC3F0E517DC92CAAF8C387461CB438E86B7C97B5714465F589A913FDE`.
- Run 64 is archived as partial: 15/60 natural losses, 409 steps, 40 defeated-blind events; readiness 133/133 and restore audits 10/10 PASS; G2 reached/restored Ante 5 but not Ante 7.
- Run 65 reuses frozen protocol, environment, and policies. Prebatch GAME_OVER hash matched run 64, reset to MENU / RED / WHITE; collector preflight passed at `2026-11-23T12:20:14+00:00` with RPC health and `play_ready`. Game 1/60 started under G0. No LLM/API calls.

# 2026-11-23 — Stage A run 65 completed (partial batch)

- Run `run_20261123_201921_stage_a_20seed_readycheck_65` stopped at its unchanged 3600-second cap after game 15 completed naturally. All 15 attempts were natural losses (five complete seeds), 468 environment steps, 43 defeated-blind events; no truncations or recorded errors.
- Readiness 154/154 PASS; snapshot restore audits 11/11 PASS. G2 reached trace Ante 4 and verified Ante 3 on all five seeds; no Ante 5/7 checkpoint in this batch. Ante 5 remains verified in run64. Stage A remains incomplete; Stage B not started. No protocol/policy/source changes and no LLM/API calls.
- Raw data hashes and per-policy summary: `outputs/run_20261123_201921_stage_a_20seed_readycheck_65/STAGE_A_BATCH_REPORT.md` and `RUN_MANIFEST.md`.

# 2026-11-23 — Stage A run 66 started

- Run `run_20261123_212803_stage_a_20seed_readycheck_66` registered 20 fresh seeds with `System.Random(20261187)`; 0 collisions among 1362 recorded unique seed strings scanned. Seed-list SHA-256: `272F38E0FB1A21314AA3C88312D51FA550F58C5F3FA9A8FE9554065894A454B2`.
- Run 65 is archived as partial: 15/60 natural losses, 468 steps, 43 defeated-blind events; readiness 154/154 and restore audits 11/11 PASS; no Ante 5/7 checkpoint in that batch. Ante 5 remains verified in run 64; Ante 7 remains the only missing Stage A target.
- Run 66 reuses frozen protocol, environment, and policies. Prebatch GAME_OVER hash matched run 65, reset to MENU / RED / WHITE; collector preflight passed at `2026-11-23T13:29:01+00:00` with RPC health and `play_ready`. Game 1/60 started under G0. No LLM/API calls.

# 2026-11-23 — Stage A run 66 completed (partial batch)

- Run `run_20261123_212803_stage_a_20seed_readycheck_66` stopped at its unchanged 3600-second cap after game 17 completed naturally. All 17 attempts were natural losses (five complete seeds plus G0/G1 on a sixth), 389 environment steps, 35 defeated-blind events; no truncations or recorded errors.
- Readiness 166/166 PASS; snapshot restore audits 9/9 PASS. G2 reached trace Ante 4 and verified Ante 3 on two seeds; no Ante 5/7 checkpoint in this batch. Ante 5 remains verified in run64. Stage A remains incomplete; Stage B not started. No protocol/policy/source changes and no LLM/API calls.
- Raw data hashes and per-policy summary: `outputs/run_20261123_212803_stage_a_20seed_readycheck_66/STAGE_A_BATCH_REPORT.md` and `RUN_MANIFEST.md`.

# 2026-11-23 — Stage A run 67 started

- Run `run_20261123_223140_stage_a_20seed_readycheck_67` registered 20 fresh seeds with `System.Random(20261188)`; 0 collisions among 1382 recorded unique seed strings scanned. Seed-list SHA-256: `A2B4254C6E9445F2DBFBA0B27F286509660C04E9C67788D5256A388A1EC304E2`.
- Run 66 is archived as partial: 17/60 natural losses, 389 steps, 35 defeated-blind events; readiness 166/166 and restore audits 9/9 PASS; no Ante 5/7 checkpoint in that batch. Ante 5 remains verified in run 64; Ante 7 remains the only missing Stage A target.
- Run 67 reuses frozen protocol, environment, and policies. Prebatch GAME_OVER hash matched run 66, reset to MENU / RED / WHITE; collector preflight passed at `2026-11-23T14:32:45+00:00` with RPC health and `play_ready`. Game 1/60 started under G0. No LLM/API calls.

# 2026-11-23 — Stage A run 67 completed at batch cap

- Run `run_20261123_223140_stage_a_20seed_readycheck_67` completed 17/60 attempts before its unchanged 3600-second cap. All 17 games ended naturally in loss (six G0, six G1, five G2); 407 steps, 37 defeated-blind events, no truncations/errors. Readiness 143/143 PASS; restore audits 10/10 PASS (Ante 1 six, Ante 3 four). G2 maximum trace Ante 4; no Ante 5/7 checkpoint. Ante 5 remains valid from run64; Ante 7 remains the only Stage A target outstanding.
- Raw SHA-256 values and per-policy results are recorded in `outputs/run_20261123_223140_stage_a_20seed_readycheck_67/STAGE_A_BATCH_REPORT.md`. No frozen protocol, policy, controller, or code changes; no LLM/API calls.

# 2026-11-23 — Stage A run 68 started

- Run `run_20261123_233455_stage_a_20seed_readycheck_68` preregistered 20 fresh seeds with `System.Random(20261189)`; 0 exact collisions among 1422 unique recorded seed strings scanned. Seed-list SHA-256: `E84A1F95BC99760E018424C547152C8F821F9944384DC0269B472356250FAB03`.
- Run 67 is archived as partial: 17/60 natural losses, 407 steps, 37 defeated-blind events; readiness 143/143 and restore audits 10/10 PASS; no Ante 5/7 checkpoint in that batch. Ante 5 remains verified in run64; Ante 7 remains the only missing Stage A target.
- Run 68 reuses the frozen protocol, environment, and policies. Prebatch terminal hash matched run67, reset to MENU / RED / WHITE; collector preflight passed at `2026-11-23T15:36:09.424281+00:00` with RPC health, 22 discovered methods, and `play_ready`. Game 1/60 started under G0. No LLM/API calls.

# 2026-11-24 — Stage A run 68 completed at batch cap

- Run `run_20261123_233455_stage_a_20seed_readycheck_68` completed 18/60 attempts before its unchanged 3600-second cap. All 18 games ended naturally in loss (six G0, six G1, six G2); 439 steps, 39 defeated-blind events, no truncations/errors. Readiness 154/154 PASS; restore audits 10/10 PASS (Ante 1 six, Ante 3 four). G2 maximum trace Ante 4; no Ante 5/7 checkpoint. Ante 5 remains valid from run64; Ante 7 remains the only Stage A target outstanding.
- Raw SHA-256 values and per-policy results are recorded in `outputs/run_20261123_233455_stage_a_20seed_readycheck_68/STAGE_A_BATCH_REPORT.md`. No frozen protocol, policy, controller, or code changes; no LLM/API calls.

# 2026-11-24 — Stage A run 69 started

- Run `run_20261124_004330_stage_a_20seed_readycheck_69` preregistered 20 fresh seeds with `System.Random(20261190)`; 0 exact collisions among 1442 unique strings scanned across output JSON/JSONL/Markdown files. Seed-list SHA-256: `08071A5596E3DF9B98D7634164CF9CBB208FC93030A2A6611F1BFA7030355928`.
- Run 68 is archived as partial: 18/60 natural losses, 439 steps, 39 defeated-blind events; readiness 154/154 and restore audits 10/10 PASS; no Ante 5/7 checkpoint in that batch. Ante 5 remains verified in run64; Ante 7 remains the only missing Stage A target.
- Run 69 reuses frozen protocol, environment, and policies. Prebatch terminal hash matched run68, reset to MENU / RED / WHITE; collector preflight passed at `2026-11-23T16:44:20.062816+00:00` with RPC health, 22 discovered methods, and `play_ready`. Game 1/60 started under G0. No LLM/API calls.

# 2026-11-24 — Stage A run 69 completed at batch cap

- Run `run_20261124_004330_stage_a_20seed_readycheck_69` completed 18/60 attempts before its unchanged 3600-second cap. All 18 games ended naturally in loss (six games per policy); 417 steps, 38 defeated-blind events, no truncations/errors. Readiness 156/156 PASS; restore audits 11/11 PASS (Ante 1 seven, Ante 3 four). G2 maximum trace Ante 4; no Ante 5/7 checkpoint. Ante 5 remains valid from run64; Ante 7 remains the only Stage A target outstanding.
- Raw SHA-256 values and per-policy results are recorded in `outputs/run_20261124_004330_stage_a_20seed_readycheck_69/STAGE_A_BATCH_REPORT.md`. No frozen protocol, policy, controller, or code changes; no LLM/API calls.

# 2026-11-24 — Stage A run 70 started

- Run `run_20261124_015123_stage_a_20seed_readycheck_70` preregistered 20 fresh seeds with `System.Random(20261191)`; 0 exact collisions among 1462 unique strings scanned across output JSON/JSONL/Markdown files. Seed-list SHA-256: `DDA4D2102ADD3A110FDA180CA33349F59D845048FB7F1D303E2791662F2FBF6A`.
- Run 69 is archived as partial: 18/60 natural losses, 417 steps, 38 defeated-blind events; readiness 156/156 and restore audits 11/11 PASS; no Ante 5/7 checkpoint in that batch. Ante 5 remains verified in run64; Ante 7 remains the only missing Stage A target.
- Run 70 reuses the frozen protocol, environment, and policies. Prebatch terminal hash matched run69, reset to MENU / RED / WHITE; collector preflight passed at `2026-11-23T17:52:38.023379+00:00` with RPC health, 22 discovered methods, and `play_ready`. Game 1/60 started under G0. No LLM/API calls.

# 2026-11-24 — Stage A run 70 completed at batch cap

- Run `run_20261124_015123_stage_a_20seed_readycheck_70` completed 15/60 attempts before its unchanged 3600-second cap. All 15 games ended naturally in loss (five games per policy); 432 steps, 41 defeated-blind events, no truncations/errors. Readiness 156/156 PASS; restore audits 10/10 PASS (Ante 1 seven, Ante 3 three). G2 maximum trace Ante 4; no Ante 5/7 checkpoint. Ante 5 remains valid from run64; Ante 7 remains the only Stage A target outstanding.
- Raw SHA-256 values and per-policy results are recorded in `outputs/run_20261124_015123_stage_a_20seed_readycheck_70/STAGE_A_BATCH_REPORT.md`. No frozen protocol, policy, controller, or code changes; no LLM/API calls.

# 2026-11-24 — Stage A run 71 started

- Registered 20 fresh seeds with `System.Random(20261192)`; 0 exact collisions among 1482 unique strings scanned. Seed-list SHA-256: `8C6CEFD4F0B8F9B2E1E9B61DB5B1D2718DBC534E1AD2A27AAA48EC62C09B596C`.
- Reused run 70's frozen runtime, collector, three policies, readiness gate, and checkpoint criteria. Verified run 70's final `GAME_OVER` hash `1f4c997e2808b713805536fd27a6077f1ccb6bf88fe492dd37b415c27777dda5`; RPC health was `ok`, 22 methods discovered, `play_ready` registered; reset to `MENU / RED / WHITE`.
- Collector preflight passed at `2026-11-24T03:01:17+08:00`; game 1/60 started under G0 seed `SFQL2WZQ4VN`. Runtime SHA-256 `8E27B4D6AE1FF77DFF5C0B3A3CB218CF6AC3DCDE04449B0A1A6E047BAD8E05C9`, collector `468284B3E8640E7531332FB90D1316889BDA7ACE200AA53C62A6486FE2C8B34B`, readiness gate `F961139B7ED5F8EFE23311A8A26D089A4861251604391644B156F4211E1F3734`. No LLM/API calls.
- Run `run_20261124_025720_stage_a_20seed_readycheck_71` stopped at its unchanged 3600-second cap after the active G2 game ended naturally. It completed 15/60 attempts, all natural losses; 433 steps, 44 defeated-blind events, no truncations/errors. Readiness 142/142 PASS; restore audits 11/11 PASS (Ante 1 six, Ante 3 four, Ante 5 one). G2 reached and restored a real Ante 5 shop checkpoint; Ante 7 remains missing. Stage A remains incomplete; Stage B not started.
- Raw hashes and per-policy results: `outputs/run_20261124_025720_stage_a_20seed_readycheck_71/STAGE_A_BATCH_REPORT.md`. No protocol/policy/controller changes or LLM/API calls.

# 2026-11-24 — Stage A run 72 started

- Registered 20 fresh seeds with `System.Random(20261193)`; 0 exact collisions among 1482 unique strings scanned across recorded outputs. Seed-list SHA-256: `B10676839BAA5651004A8CC1CABA7420D7DD48666ECB90A680A62843DC39AF3D`.
- Reused run 71's frozen runtime, collector, three policies, readiness gate, and checkpoint criteria. Verified run 71 final `GAME_OVER` hash `a9c6d225c89ba2d2b09ae3e810490d722f2631a9d0e3d2dda0ec20f7c3cd2a29`; RPC health was `ok`, 22 methods discovered, `play_ready` registered; reset to `MENU / RED / WHITE`.
- Preflight setup passed. Runtime SHA-256 `8E27B4D6AE1FF77DFF5C0B3A3CB218CF6AC3DCDE04449B0A1A6E047BAD8E05C9`, collector `468284B3E8640E7531332FB90D1316889BDA7ACE200AA53C62A6486FE2C8B34B`, readiness gate `F961139B7ED5F8EFE23311A8A26D089A4861251604391644B156F4211E1F3734`. No LLM/API calls.
- Collector preflight passed at `2026-11-24T04:06:24+08:00` (RPC health `ok`, 22 discovered methods, `play_ready`; `MENU / RED / WHITE`); game 1/60 started under G0 seed `SFQ5BM96WE7`.
- Run `run_20261124_040512_stage_a_20seed_readycheck_72` stopped at its unchanged 3600-second cap after the active G2 game ended naturally. It completed 21/60 attempts, all natural losses; 437 steps, 35 defeated-blind events, no truncations/errors. Readiness 157/157 PASS; restore audits 10/10 PASS (Ante 1 eight, Ante 3 two). No Ante 5/7 checkpoint in this batch; Stage A remains incomplete and Stage B not started.
- Raw hashes and per-policy results: `outputs/run_20261124_040512_stage_a_20seed_readycheck_72/STAGE_A_BATCH_REPORT.md`. No protocol/policy/controller changes or LLM/API calls.

# 2026-11-22 — Stage A run 57 completed

- Run `run_20261122_123500_stage_a_20seed_readycheck_57` stopped at its unchanged 3600-second cap after game 18 completed naturally. Completed 18/60 attempts (six complete seeds); all were natural losses, totaling 466 environment steps and 43 defeated-blind events.
- Readiness 167/167 PASS; snapshot restore audits 11/11 PASS. G2 reached trace Ante 4 at most; no Ante 5/7 checkpoint. No truncations or infrastructure failures. Stage A incomplete; Stage B not started. No protocol/policy/source changes and no LLM/API calls.
- Report and raw provenance: `outputs/run_20261122_123500_stage_a_20seed_readycheck_57/STAGE_A_BATCH_REPORT.md` and `RUN_MANIFEST.md`.

# 2026-11-24 — Stage A run 73 started

- Registered `run_20261124_051003_stage_a_20seed_readycheck_73` with 20 new seeds from `System.Random(20261194)`; seed-list SHA-256 `81CAC839FA060D7B1DD7DB3BE35DB8F7C5DAAD2531B06A25C21EBA722707F9C7`, no exact collisions among 1502 recorded unique seed strings scanned.
- Verified run72 terminal state against its final raw hash, RPC health and `rpc.discover`, then returned the live game to MENU / RED / WHITE. Live reset evidence: `outputs/run_20261124_051003_stage_a_20seed_readycheck_73/raw/pre_batch_state_reset.json`.
- Collector, readiness gate, environment, policies, seed-independent protocol, and metrics match the prior batch hashes. Previous run72 readiness checks were 157/157 PASS. Run73 collector preflight passed at `2026-11-24T05:13:58+08:00` (RPC ok, 22 methods, `play_ready`, MENU / RED / WHITE); first game started under G0 on `SFQMLBGQWXS`. No LLM/API calls.
- Run73 stopped at its frozen 3600-second cap after the in-flight G2 game ended naturally: 21/60 attempts across 7 complete seeds, all natural losses; 482 steps, 44 defeated blinds. Readiness 169/169 and restore audits 12/12 PASS. G2 observed Ante 4, but no Ante 5/7 checkpoint; Stage A remains incomplete. Raw hashes and breakdown are in the run report and manifest.

# 2026-11-24 — Stage A run 74 blocked before collection

- Prepared a separate continuation after run73, with a validated but not activated 20-seed candidate list. No run74 config was frozen and no game was started.
- Port 12346 was not listening. The installed BalatroBot mod remains 1.5.1, but its exact CLI package is absent locally; the cached unpinned CLI is 1.5.2 and was not used. Official PyPI access for 1.5.1 was refused (TCP 10061).
- A safe restart could not proceed because the elevated process check found a visible Balatro window. No process was stopped and no second game launched. Recovery evidence and the single required manual step are in `outputs/run_20261124_062959_stage_a_20seed_readycheck_74/RUNTIME_RECOVERY_REPORT.md`.

# 2026-11-24 — Stage A run 74 runtime recovered and collection started

- A later direct JSON-RPC check succeeded on the existing Balatro process: health `ok`, 22 methods, `play_ready`; live `GAME_OVER / RED / WHITE` hash matched run73's terminal hash. The original run74 preparation script returned to MENU / RED / WHITE and activated the separately registered 20-seed list; no process was stopped or launched.
- Collector preflight passed at `2026-11-24T06:44:11.909188+08:00`; G0 game 1/60 started on `SFQ6VZM3NA8`. Frozen environment, policies, limits, and readiness gate unchanged; no LLM/API calls.
- Run `run_20261124_062959_stage_a_20seed_readycheck_74` stopped at its unchanged 3600-second cap after 17/60 games completed naturally (five complete seeds plus G0/G1 on the sixth): all 17 losses, 436 steps, 41 defeated blinds, no errors or truncations. Readiness 141/141 and restore audits 11/11 PASS; G2 reached Ante 4, no Ante 5/7 checkpoint. Stage A remains incomplete; Stage B not started. Raw hashes and policy results are in `outputs/run_20261124_062959_stage_a_20seed_readycheck_74/STAGE_A_BATCH_REPORT.md`.
- Registered run `run_20261124_074705_stage_a_20seed_readycheck_75` with 20 fresh seeds from `System.Random(20261196)`; zero exact collisions among 6937 distinct matched seed strings in recorded outputs. Seed-list SHA-256 `D9695D8EC58653C1DF74B4CC30BFFF608362CF117A8A995C8524CC3137DF185F`. Runtime/collector/readiness hashes unchanged. Collector preflight passed at 07:48:48 local (RPC `ok`, 22 methods, `play_ready`, MENU / RED / WHITE); first G0 game started on `SFQP8QVHKSR`. No LLM/API calls.
- Run `run_20261124_074705_stage_a_20seed_readycheck_75` stopped after its unchanged 3600-second cap and natural completion of the in-flight G2 game: 18/60 attempts (six complete seeds), all natural losses; 459 steps, 41 defeated blinds, no errors or truncations. Readiness 157/157 and restore audits 11/11 PASS; G2 reached Ante 4 but produced no Ante 5/7 checkpoint. Stage A remains incomplete; Stage B not started. Raw hashes and policy results are in `outputs/run_20261124_074705_stage_a_20seed_readycheck_75/STAGE_A_BATCH_REPORT.md`.
- Registered run `run_20261124_085755_stage_a_20seed_readycheck_76` with 20 fresh seeds from `System.Random(20261197)`; zero exact collisions among 7020 distinct matched seed strings in recorded outputs. Seed-list SHA-256 `DAD0B4B68877404A81E66D49C54AAE716ABBB4D6C18396EAD62B69AF0D046BBA`. Runtime/collector/readiness hashes unchanged. Collector preflight passed at 08:58:22 local (RPC `ok`, 22 methods, `play_ready`, MENU / RED / WHITE); first G0 game started on `SFQ7HE3YF68`. No LLM/API calls.
- Run `run_20261124_085755_stage_a_20seed_readycheck_76` stopped at its unchanged 3600-second cap after 18/60 games (six complete seeds) completed naturally: all losses, 472 steps, 44 defeated blinds, no errors or truncations. Readiness 151/151 and restore audits 11/11 PASS; G2 reached and restored Ante 5 but no Ante 7 checkpoint. Stage A remains incomplete; Stage B not started. Raw hashes and policy results are in `outputs/run_20261124_085755_stage_a_20seed_readycheck_76/STAGE_A_BATCH_REPORT.md`.
- Registered run `run_20261124_100701_stage_a_20seed_readycheck_77` with 20 fresh seeds from `System.Random(20261198)`; zero exact collisions among 7103 distinct matched seed strings in recorded outputs. Seed-list SHA-256 `503C81F81C038537EF3976E35C7FE63B50DEE8C4F80FF4729D9AA212581EDC7E`. Runtime/collector/readiness hashes unchanged. Previous raw/live terminal hashes matched; RPC preflight passed and returned to MENU / RED / WHITE. Collector preflight passed at 10:08:13 local; first G0 game started on `SFQQT5BFCNS`. No LLM/API calls.
- Run `run_20261124_100701_stage_a_20seed_readycheck_77` stopped at its unchanged 3600-second cap after 15/60 games (five complete seeds) completed naturally: all losses, 442 steps, 43 defeated blinds, no errors or truncations. Readiness 144/144 and restore audits 12/12 PASS; G2 reached and restored Ante 5 but no Ante 7 checkpoint. Stage A remains incomplete; Stage B not started. Raw hashes and policy results are in `outputs/run_20261124_100701_stage_a_20seed_readycheck_77/STAGE_A_BATCH_REPORT.md`.

# 2026-11-24 — Stage A run 78 started

- Registered `run_20261124_111643_stage_a_20seed_readycheck_78` with 20 new seeds from `System.Random(20261199)`; zero exact collisions among 7185 distinct recorded seed strings scanned. Seed-list SHA-256: `50C88F4EAFD5BB76BAB2EE9F3CB67686CBBCC7E4EF2DFCBE6841185ACC3A63A8`.
- Reused run 77's frozen runtime, collector, policies, readiness gate, and checkpoint criteria. Run 77's raw terminal hash and direct live gamestate both matched `4db9daf53f49b09db7a0f2b483f5680cb5fed36de9cde1ebf8a09d2da723213c`; reset to MENU / RED / WHITE before collection.
- Collector preflight passed at `2026-11-24T11:18:45+08:00`: RPC `ok`, 22 methods, `play_ready`, `MENU / RED / WHITE`; game 1/60 started under G0 on `SFQ93SHV628`. Runtime, collector, and readiness-gate hashes unchanged. No LLM/API calls.
- Run `run_20261124_111643_stage_a_20seed_readycheck_78` stopped at the frozen 3600-second cap at `12:22:20+08:00` after its in-flight G2 game ended naturally. Completed 15/60 games (five complete seeds), all losses; 454 steps and 45 defeated blinds. Readiness 143/143 PASS and restore audits 11/11 PASS. G2 reached/restored Ante 5 twice, but no Ante 7 checkpoint. Stage A remains incomplete; Stage B not started. Raw hashes and results are in `outputs/run_20261124_111643_stage_a_20seed_readycheck_78/STAGE_A_BATCH_REPORT.md`.

# 2026-11-24 — Stage A run 79 started

- Registered `run_20261124_122439_stage_a_20seed_readycheck_79` with 20 new seeds from `System.Random(20261200)`; zero exact collisions among 7265 distinct recorded seed strings scanned. Seed-list SHA-256: `041D2A01DBFE918704723B88CC9AC7E8FE7715D294BCF429E56DFD69C2F178AB`.
- Reused run 78's frozen runtime, collector, policies, readiness gate, and checkpoint criteria. Run 78's raw terminal hash and direct live gamestate both matched `c7b406f31380f0b57cf11f6e686c5b6a30b510e2ccfabbadb52fde1cfa52fbe3`; reset to MENU / RED / WHITE before collection.
- Collector preflight passed at `2026-11-24T12:26:02+08:00`: RPC `ok`, 22 methods, `play_ready`, `MENU / RED / WHITE`; game 1/60 started under G0 on `SFQSDJRC4KT`. Runtime, collector, and readiness-gate hashes unchanged. No LLM/API calls.
- Run `run_20261124_122439_stage_a_20seed_readycheck_79` stopped at the frozen cap at `13:29:00+08:00` after its in-flight G2 game ended naturally. Completed 18/60 attempts (six complete seeds), all natural losses; 444 steps, 36 defeated blinds. Readiness 159/159 PASS and restore audits 11/11 PASS. G2 reached at most Ante 4; no Ante 5/7 checkpoint. Stage A remains incomplete; Stage B not started. Results: `outputs/run_20261124_122439_stage_a_20seed_readycheck_79/STAGE_A_BATCH_REPORT.md`.

# 2026-11-24 — Stage A run 80 started

- Registered `run_20261124_133050_stage_a_20seed_readycheck_80` with 20 new seeds from `System.Random(20261201)`; zero exact collisions among 7348 distinct recorded seed strings scanned. Seed-list SHA-256: `8F6E27E8E1B525584CE59925B4B741115B6B5B0F24CF6F286B83007B41B33721`.
- Reused run 79's frozen runtime, collector, policies, readiness gate, and checkpoint criteria. Run 79's raw terminal hash and direct live gamestate both matched `526b9bd22fc814c9a0f350907329ed08044977a395e14abea295bfc172577052`; reset to MENU / RED / WHITE before collection.
- Collector preflight passed at `2026-11-24T13:32:12+08:00`: RPC `ok`, 22 methods, `play_ready`, `MENU / RED / WHITE`; game 1/60 started under G0 on `SFQAP8XSYZ9`. Runtime, collector, and readiness-gate hashes unchanged. No LLM/API calls.
- Run `run_20261124_133050_stage_a_20seed_readycheck_80` stopped at the frozen cap at `14:38:57+08:00` after its in-flight G2 game ended naturally. Completed 12/60 attempts (four complete seeds), all natural losses; 435 steps, 46 defeated blinds. Readiness 159/159 PASS and restore audits 11/11 PASS. G2 reached/restored Ante 5 once, but no Ante 7 checkpoint. Stage A remains incomplete; Stage B not started. Results: `outputs/run_20261124_133050_stage_a_20seed_readycheck_80/STAGE_A_BATCH_REPORT.md`.

# 2026-11-24 — Stage A run 81 started

- Registered `run_20261124_144125_stage_a_20seed_readycheck_81` with 20 new seeds from `System.Random(20261202)`; zero exact collisions among 7425 distinct recorded seed strings scanned. Seed-list SHA-256: `1233E19F62A41C97F54ED46441C9EE525EE88BFAD8488ADC935C88DD23CDF1C7`.
- Reused run 80's frozen runtime, collector, policies, readiness gate, and checkpoint criteria. Run 80's raw terminal hash and direct live gamestate both matched `91f4c711e7702eaf608008ef616bf1f1ec541372fc7e918abd17bd0eb36266d1`; reset to MENU / RED / WHITE before collection.
- Collector preflight passed at `2026-11-24T14:42:52+08:00`: RPC `ok`, 22 methods, `play_ready`, `MENU / RED / WHITE`; game 1/60 started under G0 on `SFQTYW69QEN`. Runtime, collector, and readiness-gate hashes unchanged. No LLM/API calls.
- Run `run_20261124_144125_stage_a_20seed_readycheck_81` stopped at the frozen cap at `15:44:08+08:00` after seed six's G0 game ended naturally. Completed 16/60 attempts (five full seeds plus one G0), all natural losses; 436 steps, 40 defeated blinds. Readiness 147/147 PASS and restore audits 9/9 PASS. G2 reached at most Ante 4, no Ante 5/7 checkpoint. Stage A remains incomplete; Stage B not started. Results: `outputs/run_20261124_144125_stage_a_20seed_readycheck_81/STAGE_A_BATCH_REPORT.md`.

# 2026-11-24 — Stage A run 82 started

- Registered `run_20261124_154548_stage_a_20seed_readycheck_82` with 20 new seeds from `System.Random(20261203)`; zero exact collisions among 7503 distinct recorded seed strings scanned. Seed-list SHA-256: `0472CB0CFECCA1A58899D58B6D7D0E7CD55A3348C1D61A38D49A36E857999103`.
- Reused run 81's frozen runtime, collector, policies, readiness gate, and checkpoint criteria. Run 81's raw terminal hash and direct live gamestate both matched `f56c7354672f7c10f96b1f677b28466d216726ee66dbb5b71e7957d687cbf788`; reset to MENU / RED / WHITE before collection.
- Collector preflight passed at `2026-11-24T15:47:14+08:00`: RPC `ok`, 22 methods, `play_ready`, `MENU / RED / WHITE`; game 1/60 started under G0 on `SFQC9MERQW8`. Runtime, collector, and readiness-gate hashes unchanged. No LLM/API calls.
- Batch 82 stopped at the frozen 3600-second cap at `2026-11-24T16:48:29+08:00` after the in-flight game completed naturally: 15/60 attempts, all 15 natural losses, 414 steps, 37 defeated blinds. Readiness 146/146 PASS; restore audits 10/10 PASS. G2 reached Ante 4; no Ante 7 checkpoint. Direct live terminal hash matched the raw final record. Stage A remains active; Stage B was not started. Report: `outputs/run_20261124_154548_stage_a_20seed_readycheck_82/STAGE_A_BATCH_REPORT.md`.

# 2026-11-24 — Stage A run 83 started

- Registered `run_20261124_165400_stage_a_20seed_readycheck_83` with 20 new seeds from `System.Random(20261204)`; zero exact collisions among 1702 distinct recorded seed strings scanned. Seed-list SHA-256: `42D4A96DF2AD848B653BB4A11803377053E65D78FC4263D21618B42D3260C642`.
- Reused run 82's frozen runtime, collector, policies, readiness gate, and checkpoint criteria. Run 82's raw terminal hash and direct live gamestate both matched `36e8acd8fcc629f41ceaa3169b5ae23220c9ce04b17ae4ebe073cf56be678807`; reset to MENU / RED / WHITE before collection.
- Collector preflight passed at `2026-11-24T16:56:07+08:00`: RPC `ok`, 22 methods, `play_ready`, `MENU / RED / WHITE`; game 1/60 started under G0 on `SFQUJBM6KCS`. Runtime, collector, and readiness-gate hashes unchanged. No LLM/API calls.
- Paused run 83 on user request after G2 seed `SFQKS4D2VZJ` ended naturally (48 steps/calls; 400.937 sec; Ante 1 snapshot restore PASS). Six complete rows across two seeds, all losses; readiness 62/62 and snapshot audits 3/3 PASS. Collector stdout then showed a START-only seventh attempt (G0, `SFQZ5JP7X9E`), with no result row; state unknown after collector stopped, RPC 12346 unavailable. It is excluded from complete-game analysis. No new batches started. Pause evidence: `outputs/run_20261124_165400_stage_a_20seed_readycheck_83/raw/pause_record.json`.
- Consolidated run82/run83 without changing raw files: 21 complete natural games, 7 shared seeds, 13 unique restored snapshots (8 Ante 1, 5 Ante 3), plus one separately marked START-only unknown attempt. Generated `outputs/stage_a_consolidated_report.md`, `stage_a_state_coverage.csv`, `stage_a_cost_breakdown.csv`, and `stage_a_recommendation.md`; no LLM, new game, or predictive-validity run.

# 2026-11-29 — Stage A.5 action-space and probe qualification

- Added versioned opt-in action surface `balatro-action-space-v2-stage-a5`, preserving the default legacy runner. Added candidate/rule/engine/rejected statuses, seedless Agent observations, index-identity checks, decision trace recording, checkpoint stratification, and optional shared-runner hooks.
- Audited the 13 historical run82/run83 checkpoints without modifying them. All checkpoint SHA-256s, state hashes, source observation reconstructions, old restore audits, and visible card-position mappings matched. Regenerated 13 Stage A.5 views omit seeds/full-deck/runtime IDs; the 13 archived source observations did contain seed.
- Static surface changed from 8 Ante 1 cases with 2 categories/3 actions to 4/6; and from 5 Ante 3 cases with 1/1 to 4/5. 26 pack buys, 5 affordable voucher buys, and 13 rerolls pass implemented static checks; sell/use options remain CANDIDATE. The archived `pack(...)` selection action remains rejected because the pinned schema has no such RPC method.
- Matched all 13 historical selected actions to parent-state trace rows and successor hashes: 8 `buy(card=i)` and 5 `next_round`. These are archived exact-action evidence, not new action-family runs. No new action family was executed.
- Added a multi-step fixture-only recorder/full-game integration test (SHOP → BLIND_SELECT → terminal); 39/39 offline rule-policy selections remained inside the static selectable set. No action was executed in a game.
- Final command `pytest -q benchmark/tests`: 65 passed. Current runtime had no Mods directory, Lovely `version.dll`, Balatro/Steam process, or RPC listener; no launch or RPC attempt was made. Stage A.5 live gates remain blocked/partial; Stage A.6 not started. Detailed run: `outputs/run_20261129_stage_a5_action_space_v1/`.

# 2026-11-29 — Stage A.5-Close

- Added run-scoped live executor and report finalizer under `outputs/run_20261129_stage_a5_close_01/scripts/`; no shared runtime/controller code was changed. Runtime versions and installed file hashes matched the completed A.5-Live manifest.
- From the existing A1 SHOP checkpoint, replayed to a hand decision, saved/restored a real `.jkr`, captured a seedless/no-runtime-ID Observation, and ran `play(cards=[0])` (`D_A`), `discard(cards=[1])` (`S_K`), and a replay of the play branch. The exact repeated play successor hash matched; play and discard successors differed. One additional hand probe is `QUALIFIED` only for these explicit actions.
- Recorded that full raw pre-save/post-load state hashes differ only because empty inactive `shop/packs/vouchers` fields are omitted after load. The phase-active projection and 436 enumerated legal actions matched, and the recovered root was stable 3/3. Protocol/report preserve the discrepancy.
- Inspected pinned Eternal serialization and ran one exact-state non-Eternal `j_mail` sell, then bought `j_splash` from that resulting branch. This does not certify generic Joker selling.
- Created frozen restricted `BCF-A5-EVAL-v1.0`, updated the new-run qualified manifest to 3 `QUALIFIED` / 12 `PARTIAL`, and recorded 78 RPCs (0 RPC errors), 27 state-changing attempts, 13 environment actions, and 341.767 seconds from first health. See `outputs/run_20261129_stage_a5_close_01/`.
- Existing 67-test suite from A.5-Live was inherited and not repeated because shared code did not change; run scripts compiled and raw ledger/branch/manifest checks passed. Stage A.6 remains proposed and waits for explicit user authorization.

