# supplemental_diagnostic_v1 protocol

## Material Passport

- Artifact type: code experiment protocol
- Verification status: ANALYZED (pre-results)
- Provenance: independent supplemental design; excluded from frozen main benchmark

This is an independent diagnostic set. It cannot be merged with the frozen 12-pair main set or used to alter H1/H2 protocol.

## Pre-registered constructs

| intervention family | intended construct | expected response | plausible confounds | pass/fail interpretation |
|---|---|---|---|---|
| money threshold | economic affordability and opportunity-cost reasoning | buy becomes preferable only after crossing the real price threshold | item quality, interest, reroll cost, weak continuation policy | pass if engine money changes exactly and reference direction is stable |
| joker slot pressure | capacity management and sell-before-buy planning | with full slots, sell/skip preference should change; with free slot, buy can become preferable | joker synergy, sell value, ordering, hidden edition effects | pass only when slot count changes in engine and all other relevant state is held fixed |
| joker property | persistence of rental/perishable/edition consequences | rental or perishable state should change keep/sell or buy preference | property-specific scoring, timing, card identity | pass only for a saved engine checkpoint or official action that changes the property; JSON-only edits fail |
| hands/discards resource | short-horizon tactical resource valuation | reducing/restoring hands or discards should alter play/discard/next-round preference | current blind, hand composition, random draw, exact resource semantics | pass if `set`/action changes live counters and replay is deterministic enough for CI |

Each pair has base, one engine-level causal variant, and a representation-only control. Reference ordering and CI inclusion are inherited unchanged from `PROTOCOL.md`.

## Sampling and exclusion

The target is **at least six Stage-B-confirmed pairs per family that passes the
engine-validity audit**. The preferred design is 3 families × 6 pairs = 18. If
`joker_slot_pressure` remains non-isolated, the fallback is at least eight valid
money pairs and eight valid hands/discards pairs. This fallback does not lower the
existing confidence-interval or action-gap rule.

Every candidate, including rejected rows, must retain:

- `candidate_id`, `pair_id`, seed, split and checkpoint hashes;
- direct changed variable and complete derived state diff;
- base/causal/control legal-action sets;
- Stage-A estimates and Stage-B estimates, continuation count and CI;
- one of `no_preference_change`, `reference_uncertainty`, `intervention_impurity`,
  `engine_failure`, `phase_reset`, `control_hash_mismatch`, or `other`;
- a short human-readable note.

No candidate may be hand-tuned after looking at model responses. The only permitted
screening reuse is an existing real development checkpoint as provenance evidence;
it must be re-collected or independently confirmed before entering this dataset.

## Stage A / Stage B separation

**Stage A — development screening.** Use a cheap continuation budget (for example,
five continuations) only to locate decision-boundary candidates. Stage-A rows are
exploratory and cannot support a diagnostic claim or a model result.

**Stage B — independent confirmation.** Re-load the original checkpoint and generate
new continuation seeds with the unchanged `FrozenRandomHandPolicy`, two-blind horizon,
value function, bootstrap CI, `confident_best`, and action-flip inclusion rule from
`BCF-PROTOCOL-001`. The continuation draws used in Stage A must not be reused as the
evidence for final inclusion. The same rule applies to control ordering.

## Engine-validity gates by family

| Family | Required gate before Stage B | If gate fails |
|---|---|---|
| money/economic | Live money diff; legal-action-set change recorded separately from same-action preference change; derived price/economy fields audited | Keep as rejected or exploratory; do not call a newly available action a causal preference flip |
| hands/discards | Counter visible in live `gamestate`, survives save/load, and changes the next legal gameplay boundary or downstream rollout | Mark `phase_reset` / `engine_failure`; no final pair |
| Joker slot pressure | Action-induced pair must report money, Joker composition, inventory and all other collateral diffs; no direct setter is assumed | `NOT_CONFIRMATORY_READY` unless a complete collateral audit makes the construct interpretable |
| Joker property | Natural engine checkpoint or verified in-game/mod action; no JSON-only edits | Exclude as `future_extension` |

## Model-run gate

No supplemental random, greedy, Qwen, or ablated runs may start until all of the
following exist and are signed in the run manifest:

1. `SUPPLEMENTAL_CONSTRUCT_MAP.md` and its decision-stage revision
   `SUPPLEMENTAL_CONSTRUCT_MAP_V2.md`;
2. `SUPPLEMENTAL_INTERVENTION_AUDIT.md` and machine-readable audit rows;
3. `ABLATION_AUDIT.md` and a clean, pre-registered `ABLATION_PLAN.md` (or an explicit
   `TARGETED_ABLATION_NOT_CLEAN` stop);
4. independent Stage-B reference values and rejection registry;
5. supplemental dataset checksum and version lock.

As of 2026-09-15, items 1 and 3's audit are written, but the real RPC is not
currently healthy and no supplemental Stage-B pair has been independently confirmed.
The supplemental protocol is therefore **not frozen** and no model results are
reported.
