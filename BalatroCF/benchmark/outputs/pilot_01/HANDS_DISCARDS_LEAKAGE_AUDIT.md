# Hands / Discards Leakage Audit

## Material Passport

- Artifact: pre-results observation and action-surface audit
- Date: 2026-09-15
- Target stage: `SELECTING_HAND`
- Target ablation: prospective `resource-count observation ablation`
- Status: `ANALYZED / ACTUAL SUPPLEMENTAL CASES PENDING`
- No model or ablated run was executed

## Current observation and action surface

The shared Agent prompt serializes `state_before` and `legal_actions`. In a
`SELECTING_HAND` state the observation may expose:

- `round.hands_left` and `round.discards_left` (direct target fields);
- `round.hands_played` and `round.discards_used` (derived history cues);
- hand cards and their effects;
- Joker/voucher effects that can alter resource totals;
- state/round/blind information.

The existing shared legal-action extractor always offers `play` when there are cards
and offers `discard` only when `discards_left > 0`. It does not add a separate button-
availability field. Therefore:

- `discards=0` versus `discards=1` directly leaks through the legal-action set;
- `discards=1` versus `discards=2` should preserve the current extractor's action set;
- positive `hands` values normally preserve the `play` action, but a zero value can
  change phase/terminal semantics and is unsuitable for a clean target pair.

## Redundant-cue audit

| Cue | Can reveal target after count masking? | Mitigation / decision |
|---|---:|---|
| Presence of `discard` in `legal_actions` | yes for 0 vs positive | only use positive-vs-positive values, preferably 1↔2 |
| `hands_played` / `discards_used` | potentially; model may infer totals from known deck/voucher rules | audit actual cases; do not mask after seeing results |
| Joker/voucher text | potentially; effects can add/remove hands or discards | exclude or stratify states with resource-changing effects unless fully accounted for |
| Hand composition | does not reveal the exact count, but can dominate action value | hold identical by branching from one checkpoint |
| Blind/state/round fields | may indicate a reset boundary | validate persistence and keep identical |
| Button availability | represented only by `legal_actions` in the current harness | require exact action-set equality |
| Free-form textual summary | none is added by `_prompt`; card-effect strings remain | inspect actual observation diff before freeze |

## Clean-ablation requirements

A `resource-count observation ablation` can be pre-registered only if every final
target pair passes all of these checks:

1. base and causal legal-action keys are identical and in identical order;
2. both resource values are positive (preferred deltas: hands 1↔2 or 2↔3; discards
   1↔2);
3. the live counter persists through save/load and at least one downstream gameplay
   action;
4. all hand cards, blind state, Joker/voucher effects and non-target counters match;
5. no remaining observation field deterministically reconstructs the masked count;
6. only the Agent-visible count is masked; engine state and action schema are unchanged.

The ablation would be an information ablation, not an internal-capability ablation.
Primary expected effects are higher normalized regret and lower causal-flip accuracy
for the hands/discards family; money/property families and representation controls are
negative controls.

## Current decision

The family can avoid direct legal-action leakage by using positive-vs-positive values,
but no five-checkpoint live persistence set exists yet, and actual observations have
not been audited for reconstructable resource history. It is therefore **not yet a
clean ablation target**. The current overall ablation status remains
`TARGETED_ABLATION_NOT_CLEAN` until the engine-validation and case-level leakage gates
pass.
