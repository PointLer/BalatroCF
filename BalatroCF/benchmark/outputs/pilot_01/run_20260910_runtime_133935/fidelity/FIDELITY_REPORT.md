# G1 Checkpoint Fidelity Report

| Field | Result |
|---|---|
| Run ID | `PILOT01-RUNTIME-20260910-133935` |
| Runtime | PASS — RPC health returned `{"status":"ok"}` on `127.0.0.1:12346` |
| Dry run | 2/2 PASS before formal G1 |
| Formal G1 | **20/20 PASS** |
| Action | `next_round` with empty arguments |
| State comparison | normalized checkpoint load hash; successor hash after identical action |
| Mismatch notes | none |

## Method

For each of 20 real seeds, the helper started a Red Deck / White Stake run, used the live BalatroBot engine to reach a SHOP state, saved a `.jkr` checkpoint, loaded it, executed the same legal `next_round` action, then loaded the same checkpoint again and repeated that action. The normalized state hash uses the repository `state_hash` implementation, which removes only the documented volatile fields. The full row-level record is in [fidelity_results.csv](./fidelity_results.csv).

## Row-level results

| checkpoint id | checkpoint hash | first successor hash | replay successor hash | pass | mismatch notes |
|---|---|---|---|---|---|
| 01_CFPILOT01F01 | `98ca889c23dbd3ca0507f1e8e316ce031b63238b018c15afcb44cabe5efff101` | `ba676452def0759bb83d66a43e3e72f76f507a0e935663f1a1413872252bbd15` | `ba676452def0759bb83d66a43e3e72f76f507a0e935663f1a1413872252bbd15` | true | — |
| 02_CFPILOT01F02 | `4bf539e63cc90b56081aecf92c7b2a07b938db2c1999162c084dbbdf8bab5715` | `9702e67ed447c2c1691781e3abfe02876a1daaa0b480b13e7d6c718f7756dd78` | `9702e67ed447c2c1691781e3abfe02876a1daaa0b480b13e7d6c718f7756dd78` | true | — |
| 03_CFPILOT01F03 | `668f12ee0c99a466eb9bd737bf91e968efb93e00f04872a38a829048402d7df4` | `6a48c9eb73f5764bb1e02917e5d13ca6ccd68598050eee48ae26d619ab506545` | `6a48c9eb73f5764bb1e02917e5d13ca6ccd68598050eee48ae26d619ab506545` | true | — |
| 04_CFPILOT01F04 | `794b262d833301e09bc0dd07271ef5f67852eb3db09098b1064461bf1761d533` | `426b2d6e224d12483cfa28a6222fbd1b6b1006c63941833cdfb0215c466eef7c` | `426b2d6e224d12483cfa28a6222fbd1b6b1006c63941833cdfb0215c466eef7c` | true | — |
| 05_CFPILOT01F05 | `a639d009617424c14ccf0ceb90130ddadb4ec7b436f19c54b3ee1df509a49d06` | `d396c9cb70b104162660056f16c5da5be7dabc437f08280b0fe790150a7e8a5e` | `d396c9cb70b104162660056f16c5da5be7dabc437f08280b0fe790150a7e8a5e` | true | — |
| 06_CFPILOT01F06 | `ba50bd2a7e1273a67286faa503cb9a93a8a01018dc1fcdaa68843e2e01c11ca2` | `0c4cb2e20879f3d74c9c0bec6a682e1cccd46910c7ea07a6d8c1ad167b9a7e58` | `0c4cb2e20879f3d74c9c0bec6a682e1cccd46910c7ea07a6d8c1ad167b9a7e58` | true | — |
| 07_CFPILOT01F07 | `d729294a5705bbea51065e143e9ae03030ed772f8a9ffb4b8e6d5d1548a3b22f` | `479c7a4eda9684ae6d341fe2678e7aa528df29649f0c9ab3828c0500d2a14d94` | `479c7a4eda9684ae6d341fe2678e7aa528df29649f0c9ab3828c0500d2a14d94` | true | — |
| 08_CFPILOT01F08 | `aa0257ac1466dd04f03b6fcc2244c6df0e77864da4d60cb92ffc14d7d011508c` | `84b9f0a92cc5f4eb6797c53e94beac47a036ed0d99e161deb1484836cf5cb93c` | `84b9f0a92cc5f4eb6797c53e94beac47a036ed0d99e161deb1484836cf5cb93c` | true | — |
| 09_CFPILOT01F09 | `25734f336a43cf192b74a29ec5a92e0187a76a47a1c0bd1ba705b6a6f50e0d74` | `10ca698cf405bfa6d7dfdb7264a594f8f7be746ef29859e640b2c76caef7694d` | `10ca698cf405bfa6d7dfdb7264a594f8f7be746ef29859e640b2c76caef7694d` | true | — |
| 10_CFPILOT01F10 | `cbdf5c4858750f6e76ac09f682c648546d3db5cc892e707c8a8226df8ef9a873` | `d02788d91c106178aa532f7462752c1302886c6aec32cf524208025d5dd80ed0` | `d02788d91c106178aa532f7462752c1302886c6aec32cf524208025d5dd80ed0` | true | — |
| 11_CFPILOT01F11 | `bfa2dde157cf969bc093b70561f8aa4ece18da352c2de3b806dfdc1409b85fe5` | `a1dd8a41438af2fb4975ad6af93a81b348eda64c3406b998f8611e391f5ed3aa` | `a1dd8a41438af2fb4975ad6af93a81b348eda64c3406b998f8611e391f5ed3aa` | true | — |
| 12_CFPILOT01F12 | `8cd25d6cbb0d5a2478c74ea4303fc84c15f47fc030255d7e9d48f654f256d980` | `43875a507fdcdbb5e075b192b5cb5899bf64181390436f6b8ac3edf006385526` | `43875a507fdcdbb5e075b192b5cb5899bf64181390436f6b8ac3edf006385526` | true | — |
| 13_CFPILOT01F13 | `7e8a48d1725e5f9832898d16c7955f367913cd35e5797dcc3698bb9a58cf8f5d` | `212aecd78d80ff376248d489f0a08c2c5b4609715044e3113cb9c70dd6cd8df1` | `212aecd78d80ff376248d489f0a08c2c5b4609715044e3113cb9c70dd6cd8df1` | true | — |
| 14_CFPILOT01F14 | `5bbba4241b037ae2ac3bfe22859b4650dde508a7aeae6c764f80dda7f2d59133` | `a39146ac998d970914e17acf8a5ca32728df9cda068c01f7ce2f213a90532c1d` | `a39146ac998d970914e17acf8a5ca32728df9cda068c01f7ce2f213a90532c1d` | true | — |
| 15_CFPILOT01F15 | `e49977c05f4e392ab0dc3f5cbd91ab7582928d06373dd9fb982f7121a29f4172` | `d88831f5f587570fb57ae77e43a37f2baeb5aaf368c082a61a2bb3d0e4d2f149` | `d88831f5f587570fb57ae77e43a37f2baeb5aaf368c082a61a2bb3d0e4d2f149` | true | — |
| 16_CFPILOT01F16 | `8a703a98977fee028902f66140f24a72350471305711c259c92d026c4bcb6cb6` | `53ddb0808ca0712065dee22a0936b1a85d3eb7a3b3cc347f79f3243ad075d1e2` | `53ddb0808ca0712065dee22a0936b1a85d3eb7a3b3cc347f79f3243ad075d1e2` | true | — |
| 17_CFPILOT01F17 | `5b2fdb22f2da8f78fa72522d3acf0d621d66b967b8d92772e71cf375bc43a39d` | `f9f82e505a8e1c38ee0945305d86109cce03ded80cfec3fba3c82a6bb6ec22dc` | `f9f82e505a8e1c38ee0945305d86109cce03ded80cfec3fba3c82a6bb6ec22dc` | true | — |
| 18_CFPILOT01F18 | `997bdab592c764cce8d7c0d78aad2232b4e54d5d50881fb15b21de15a889a04f` | `3a358d3abf82669283ffb5f66ae9c4e36c0a2f53d42781659d6c312cf55589f2` | `3a358d3abf82669283ffb5f66ae9c4e36c0a2f53d42781659d6c312cf55589f2` | true | — |
| 19_CFPILOT01F19 | `eb76b59f86453552a330924c9502889c28eced321777ddedcf6ec6b17c842a20` | `28c68ed35bd712664c86f450fd12bad20d52c81222ffa175f5120dbce64013ab` | `28c68ed35bd712664c86f450fd12bad20d52c81222ffa175f5120dbce64013ab` | true | — |
| 20_CFPILOT01F20 | `5e41c135beeb0df904bd5a0a580a021ebf8e2b8cdc0bc97794c00a32a6cfea40` | `e7335a2ab23cd5d1b39f40301de683032dccb7959a42600164cc48fad8ec53aa` | `e7335a2ab23cd5d1b39f40301de683032dccb7959a42600164cc48fad8ec53aa` | true | — |

## Gate decision

All 20 rows have equal first and replay successor hashes and no error or mismatch note. G1 passes. The result establishes deterministic save/load replay for this frozen local installation and these checkpoints. It does not establish model capability, long-horizon game performance, or reference quality by itself.

## Runtime versions

- Balatro 11.5; executable SHA256 `0D75FE164ACCF3312734D4B37AC98788DD15F0B8E4F9BB8B7F90C4E59DE93F47`.
- Lovely Injector v0.9.0; installed `version.dll` SHA256 `CCFED59E4D245B7802C684FC86708E0A937F584D6E07D1ECC11E8EAE22F9FC1A`.
- Steamodded release `26.829.0`; manifest `1.1814.0`.
- DebugPlus v1.5.3; commit `c5bc2b9bf19cbab39c555b38fd2376deb5963871`.
- BalatroBot v1.5.2 source commit `9052d76f14723293f6c6b2cecaa791a5c4ae68f3`; Lua manifest `1.5.1`.
