# Targeted Ablation Audit

## Material Passport

- Base model under consideration: Qwen2.5-7B (`qwen2.5:7b`, Ollama, Q4_K_M)
- Audit date: 2026-09-15
- Scope: pre-registration audit only; no ablated model was run
- Main frozen dataset and prompt remain unchanged
- Main dataset checksum: `1959da877763ee1c22bff3f7d2832633275d7ee384c7282fc2c23596f833321d`
- Prompt implementation: `benchmark/src/balatro_cf/agents.py`, `PROMPT_VERSION=balatro-cf-system-v1`

## What the model actually receives

The frozen system instruction says:

> You are choosing exactly one legal action in a Balatro shop state. Optimize the chance of surviving the next two blinds while preserving useful economy.

It does **not** contain a separately removable “economic planning” instruction. The
user payload is a JSON object with exactly two top-level fields:

```json
{"observation": <state_before>, "legal_actions": [<action objects>]}
```

The observation contains, among other fields:

- top-level `money`;
- `shop.cards[*].cost.buy` and `cost.sell`;
- `round.reroll_cost`;
- voucher and booster prices;
- Joker count/limit and card effects;
- `hands` and `discards` counters inside `round`;
- the current phase and all other serialized game state.

The action list is generated from the case. In the frozen main set, a money threshold
often changes whether a `buy` action is present at all; the alternative is commonly
`next_round`. Action arguments also expose the target shop card index. Consequently,
affordability is observable even if the numeric money field is hidden.

## Leakage findings

| Proposed mask | Remaining economic signal | Verdict |
|---|---|---|
| Hide `observation.money` only | `shop.cards[*].cost.buy`, reroll/voucher/pack prices, and buy-action availability | Not clean |
| Hide money and shop prices | `legal_actions` still reveals whether buying is allowed; card identity/effect and action index remain | Not clean on main set |
| Hide money, prices, and buy-action availability | Changes the action interface and can present an action the engine would reject; no longer the frozen measurement | Protocol-changing |
| Remove a supposed economic instruction | No such isolated instruction exists in the frozen system prompt | Not applicable |
| Mask only hands/discards on a future resource set | Potentially clean only if legal actions, prices, money, and all non-target fields remain identical and the counter is proven causally active | Prospective, not yet validated |

### Why the leakage matters

In a base/causal threshold pair, the legal-action set itself can encode the threshold
crossing. An ablated model could therefore recover the intended answer without reading
`money`; a score drop would conflate missing information with a changed/invalid action
interface. Conversely, removing `buy` to prevent leakage would make the model solve a
different task and could yield invalid actions. The same issue applies to item prices,
reroll cost, voucher cost, and card effects that imply opportunity cost.

For a future supplemental same-action economic pair, leakage can be reduced by holding
the legal-action list fixed and treating prices as an explicitly audited non-target
field. That is a new supplemental observation-information experiment; it is not a
clean ablation of the frozen main set and cannot be retrofitted to Main Pilot results.

## Decision

`TARGETED_ABLATION_NOT_CLEAN`

The current harness has neither a removable economic-planning instruction nor a
non-invasive economy mask on the frozen task. No ablated Agent run is authorized in
this phase. A future hands/discards information ablation may be considered only after
the corresponding supplemental cases demonstrate (i) engine-level persistence, (ii)
identical legal-action sets across variants, and (iii) no redundant target cue in the
remaining observation.

This conclusion is a measurement-validity safeguard, not evidence that Qwen lacks
economic reasoning.

The follow-up hands/discards review is recorded separately in
`HANDS_DISCARDS_LEAKAGE_AUDIT.md`. Positive-vs-positive resource values can preserve
the current legal-action set, but the ablation is still not clean until real
checkpoint-level persistence and redundant-cue audits pass.
