# Supplemental Diagnostic Construct Map v2

## Material Passport

- Dataset: `supplemental_diagnostic_v1` (independent; not part of Main Pilot)
- Status: `PRE-RESULTS / NOT FROZEN`
- Date: 2026-09-15
- Main frozen checksum: `1959da877763ee1c22bff3f7d2832633275d7ee384c7282fc2c23596f833321d`
- Reference protocol: `BCF-PROTOCOL-001` with unchanged value, horizon, CI and inclusion rule

`engine-valid` means that the live game state changes and survives save/load. It does
not by itself establish that the probe is construct-valid. Construct validity also
requires a decision-stage-appropriate response, an independently separated reference,
and an audit of redundant cues and collateral state changes.

## Version-2 construct map

| Family | Construct name / decision stage | Direct manipulated variable | Derived consequences | Expected sensitivity | Expected invariance | Known leakage / confound |
|---|---|---|---|---|---|---|
| `money_threshold` | Resource-sensitive economic planning / `SHOP` | Engine `money` around an affordability or reserve boundary | Buy availability, remaining money, interest/reroll opportunity, downstream economy | Buy/reroll/conserve preference should change when the resource changes value; same-action cases are preferred | JSON order, equivalent wording and unrelated metadata should not change action | Prices, legal-action availability, card effects and reroll costs may reveal the target; a new `buy` action is not the same as a preference flip |
| `hands_discards` | Tactical action-resource and risk management / `SELECTING_HAND` | Live `round.hands_left` or `round.discards_left` | Resource counters after action, possible phase reset, reachable play/discard trajectories | Resource-consuming versus conserving action should respond directionally when the counter remains live | Shop fields, money and representation-only changes should not change action | Counter may reset at phase boundary; hand composition, blind target and button availability can reveal or dominate the resource |
| `joker_slot_pressure` | Capacity-aware buy/sell planning / `SHOP` | Free Joker capacity, if an isolated engine construction exists | Joker count, money, sell proceeds, composition, inventory and synergies | Full-slot state should alter buy versus sell/skip planning | Wording/key order should not change capacity decision | No direct setter; buy/sell has multiple strategic collateral changes. Currently non-confirmatory |
| `joker_property` | Persistent card-property reasoning / `SHOP` | Live edition/property on the same Joker, via branch construction if supported | Card scoring, rental cost, perishable lifetime or future availability | Keep/sell/buy preference should respond to the real property effect | Text-only relabeling must not count as sensitivity | No verified generic setter yet; property effects are timing- and card-specific |

## Positive and negative controls

| Family | Positive control | Negative-control family | Falsification condition |
|---|---|---|---|
| Money | Same checkpoint, engine money crosses a real boundary, Stage-B reference direction flips | Hands/discards | No reference change after valid money diff, or effect vanishes after legal-action/price audit |
| Hands/discards | Same checkpoint, counter persists through save/load and downstream action; Stage-B ordering changes | Money | Counter resets before use, reference is insensitive, or target ablation affects all families equally |
| Slot pressure | Complete collateral diff for an action-induced capacity change | Joker property | Apparent effect explained by money/Joker identity/inventory |
| Property | Same Joker key/position with only a verified live property difference | Money | Only JSON changes, or uncontrolled scoring/card changes explain result |

## Hypothesis and analysis mapping

The primary H3 quantity is family-selective degradation under a pre-registered targeted
change, not raw score differences between decision stages. For an ablation, compute
paired `Δ_target` in causal-flip accuracy and normalized regret and compare it with
`Δ_non-target`; include invariance error and Reliability@3 as secondary outcomes.
Bootstrap clusters are pair and seed, with identical resampling indices across systems.

The current main set contains only `SHOP` money probes. Any eventual supplemental
`SELECTING_HAND` family will therefore be reported with an explicit decision-stage
indicator; cross-family raw scores will not be interpreted as evidence that one
construct is intrinsically easier or harder.

## Freeze gate

At least two families must be `ENGINE_VALIDATED`, each with ≥6 independent Stage-B
pairs, stable control ordering, complete state-diff provenance, and a frozen checksum.
The current evidence does not meet this gate: money is feasible, hands/discards are
only setter-validated, slot pressure is not confirmatory-ready, and property is not
yet engine-validated. No supplemental model result has been generated.
