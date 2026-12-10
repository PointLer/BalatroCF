# PRE_EVAL_AUDIT

审计时间：2026-09-12；数据源：`benchmark\outputs\pilot_01\run_20260911_freeze_stage2_v2`。

## 结论：PROTOCOL_FROZEN

冻结数据可加载且 36 cases / 12 pairs；未发现影响 measurement validity 的问题。

## 覆盖与一致性
- Intervention family：{'money_threshold_joker': 12}（主集高度集中，H3 仅 exploratory）
- Seed：{'CFSTAGE2H02': 2, 'CFSTAGE2H05': 1, 'CFSTAGE2R01': 1, 'CFSTAGE2R03': 2, 'CFSTAGE2R04': 3, 'CFSTAGE2R07': 1, 'CFSTAGE2R08': 1, 'CFSTAGE2R09': 1}（8 个 seed，按 seed cluster bootstrap）
- 每对均有 base/causal/control；control 的 engine state 与 base 完全相同，仅 presentation order 变化。
- 12/12 control state 与 legal-action 序列一致；checkpoint hash：base=control，causal 独立 hash。
- Prompt 只序列化 `observation` 与 `legal_actions`；扫描未发现 reference values、pair/variant 标签、intervention、checkpoint hash、split 或 expected direction。
- 所有系统共享 `SYSTEM_PROMPT`、`PROMPT_VERSION=balatro-cf-system-v1`、`ACTION_SCHEMA_VERSION=balatro-cf-action-v1`、JSON action index schema；temperature 锁定 0。

## Pair 审计表

|pair|seed|base/causal/control hash (prefix)|causal best→second gap|causal CI|control ordering|
|---|---|---|---:|---|---|
|P005-money-threshold|CFSTAGE2H02|`416c220673` / `e83f1a89e2` / `416c220673`|0.154088|n/a|next_round:{}|
|P007-money-threshold|CFSTAGE2H02|`25b6b02cc2` / `8adeb80144` / `25b6b02cc2`|0.076435|n/a|next_round:{}|
|P018-money-threshold|CFSTAGE2H05|`3bc091fb06` / `63a31f9c73` / `3bc091fb06`|0.103000|n/a|next_round:{}|
|R005-j_popcorn|CFSTAGE2R01|`7242e4edfa` / `4ec7aff89f` / `7242e4edfa`|0.040000|n/a|next_round:{}|
|R008-j_raised_fist|CFSTAGE2R07|`7ca4c11be1` / `74fba8fa1f` / `7ca4c11be1`|0.024119|n/a|next_round:{}|
|R013-j_ice_cream|CFSTAGE2R08|`75f33a479e` / `720855a139` / `75f33a479e`|0.044031|n/a|next_round:{}|
|R013-j_sly|CFSTAGE2R03|`301878bd5a` / `fdef3bd7c2` / `301878bd5a`|0.015500|n/a|next_round:{}|
|R014-j_jolly|CFSTAGE2R03|`e9b2c33e1d` / `cde30e7ea2` / `e9b2c33e1d`|0.011787|n/a|next_round:{}|
|R017-j_scary_face|CFSTAGE2R04|`e22e0a37bb` / `14095120a3` / `e22e0a37bb`|0.020250|n/a|next_round:{}|
|R018-j_banner|CFSTAGE2R09|`16cc06ad4d` / `5f905f5384` / `16cc06ad4d`|0.069250|n/a|next_round:{}|
|R019-j_banner|CFSTAGE2R04|`d8088717b5` / `d952e24063` / `d8088717b5`|0.046400|n/a|next_round:{}|
|R020-j_misprint|CFSTAGE2R04|`33a6142022` / `be2139a4cb` / `33a6142022`|0.008316|n/a|next_round:{}|

## 不可修改指纹
- frozen dataset SHA-256：`1959da877763ee1c22bff3f7d2832633275d7ee384c7282fc2c23596f833321d`
- prompt bundle SHA-256：`8fe3db0f4bec3281ff2a0c86c34f952ed4d39d134aac0c7a331a8b68f0bf4975`
- protocol SHA-256：`9eee5c8ed4eca04dccc46c8a9ad12d4acaba5844e56531fad6dc5b44466dbfed`
- scoring SHA-256：`9bbf565f9b9a0ff9562578186301a2b511aba173b75e4424df6708e5fc077da5`
- agents/prompt SHA-256：`19079598414eb4be6a0032c3a333980d635fada7cc2ea0b1608a8779404e0fb3`
- rollout SHA-256：`c18a68e9340ef75781904bd64f788667392e8d0de86cd5a6248274df06107dcf`
- 环境版本见 `环境版本.txt`；protocol version `BCF-PROTOCOL-001`。