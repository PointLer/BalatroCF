# Stage A.5-Live run changelog

- Reconciled live Balatro/BalatroBot/Mod versions with run82/run83 and verified RPC health/discovery/gamestate without restarting or reinstalling dependencies.
- Added a version-scoped live `pack` method override in `action_space.py` based on inspected Mod source plus successful `pack(skip=true)` and `pack(card=0)` engine actions; kept archived discovery unchanged and documented its omission.
- Tightened Tarot/Spectral pack-target classification: in-range target indices alone remain CANDIDATE unless exact card-specific target requirements are known.
- Added live action validation for ordinary purchase, reroll, booster purchase/select/skip, voucher purchase, consumable sell/use, and full-slot Ante 3 reroll; unsafe Joker sell was not executed because the endpoint lacks an Eternal guard.
- Added a bounded 4-decision forward/replay harness and captured full Agent-visible observations for a real shop/hand trajectory; replay matched 5/5 successor state hashes.
- Tests: targeted 12 passed; full benchmark 67 passed. No frozen Main/supplemental data, historical raw result, prompt, seed list, or score was changed.
- Live counts: 69 itemized RPCs; 31 state-changing; 20 environment actions; 0 logged failures; 0 model calls; 0 full games.
