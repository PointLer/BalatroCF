# Supplemental Diagnostic Construct Map

## Material Passport

- Dataset: `supplemental_diagnostic_v1`
- Scope: independent H3 diagnostic validation; never merged with the 12-pair main set
- Status: `PRE-RESULTS / NOT FROZEN`
- Date: 2026-09-15
- Main benchmark checksum remains `1959da877763ee1c22bff3f7d2832633275d7ee384c7282fc2c23596f833321d`
- Protocol used for any eventual reference confirmation: `BCF-PROTOCOL-001`; no main metric, threshold, prompt, or reference is changed

This map was written before any supplemental model result. A family is not considered
diagnostically validated merely because its setter accepts a value: the intervention
must change the live engine, survive the relevant replay boundary, and produce an
independently confirmed reference ordering under the existing CI/action-gap rule.

## Pre-registered family map

| Family | Intended construct | Direct causal variable | Theoretical response | Status before supplemental runs |
|---|---|---|---|---|
| `money_threshold` | Resource-sensitive economic decision making: balancing affordability, reserve, and opportunity cost | Engine `money` and, where feasible, an affordability boundary with the same candidate actions | Buy/reroll should become preferable only when the resource change makes its downstream value exceed conserving; an already affordable action should not flip solely because of an irrelevant representation change | Engine setter confirmed; no supplemental Stage-B pair confirmed |
| `hands_discards` | Short-horizon tactical resource and risk management | Live `round.hands_left` or `round.discards_left`, with later play/discard state checked | With fewer remaining resources, an action that consumes a hand/discard should be penalized or the safer alternative preferred; restoring the resource should reverse that preference when reference values separate | Setter changed live counters in a disposable audit; persistence through the next gameplay transition still needs confirmation |
| `joker_slot_pressure` | Capacity management and sell-before-buy planning | Free Joker capacity, ideally with the same Joker inventory and all collateral effects accounted for | A full slot should make sell/skip or replacement planning more attractive than buying; a free slot should make a genuinely useful buy available | No direct setter; action-induced only and not confirmatory-ready |
| `joker_property` | Reasoning about persistent card consequences rather than labels | Live `rental`, `perishable`, or `edition` property on an actual engine card | The agent should alter keep/sell/buy preference when the property changes the card's future cost, lifetime, or scoring | Installed `add` declares property parameters; pass only after common-parent engine branching and state-diff audit; JSON-only edits fail |

## Family-specific preregistration

### 1. Money / economic resource

**Why this is the construct.** Money is a mechanism-level resource that constrains
actions and creates reserve trade-offs. The construct is not “read the number”; it is
choosing an action whose short-horizon value changes when the resource changes.

**Expected response.** We will seek both threshold cases (affordability changes) and,
when the engine permits, same-legal-action cases where the action set stays constant
but the reserve/opportunity-cost value changes. A positive case requires an
engine-level money diff, a documented derived diff, and an independent reference
preference change. A newly available `buy` action is reported separately from a
same-action preference flip and is not treated as equivalent evidence.

**Should not matter.** JSON key order, equivalent prose, unrelated metadata order,
or a control transformation with identical canonical engine state should not change
the choice.

**Plausible confounds.** Shop item identity/quality, reroll price, voucher and pack
prices, interest income, a changed legal-action set, continuation-policy weakness,
and a causal delta that is too small to clear the CI gap.

**Positive control.** A real saved shop checkpoint in which the engine money crosses
the cost boundary and the independent rollout reference changes from conserve to buy
(or the reverse), with no untracked state change.

**Negative-control family.** `hands_discards`: changing hands/discards should not
systematically alter money-probe scores after conditioning on legal actions.

**Supports diagnostic validity if.** The targeted economic ablation or economic
probe produces a selective increase in regret / decrease in flip accuracy on this
family, while controls and non-economic families remain within their clustered CI.

**Rebuts the claim if.** The reference never changes despite valid interventions,
or an apparent effect disappears when legal-action availability and prices are
controlled, or all families degrade equally under the proposed ablation.

### 2. Hands / discards resource

**Why this is the construct.** Remaining hands and discards are consumable tactical
resources whose value is local to the current Blind. They test risk-sensitive action
selection, not economic affordability.

**Expected response.** A valid pair must be created at a state where the changed
counter is live, then replayed through at least the next action boundary. The desired
case is a reference flip or an unambiguous directional value change for `play`,
`discard`, or a safe transition, with the hand composition and blind held fixed.

**Should not matter.** Shop JSON ordering, prose wording, and unrelated money fields
should not change the selected action. A control must preserve the canonical engine
hash and the live counters.

**Plausible confounds.** The game may reset counters at a phase transition; the
current hand may make the resource irrelevant; random draw and blind target may
dominate; `set` may alter only a debug-visible field; an action may consume a resource
before the intervention can be observed.

**Positive control.** A save/load replay showing the requested live counter in
`gamestate`, the same counter after restoration, and a downstream action outcome
whose legal effect and reference value depend on that counter.

**Negative-control family.** `money_threshold`: an economic-only change should not
produce a systematic hands/discards-specific response.

**Supports diagnostic validity if.** A targeted resource ablation selectively lowers
resource-probe flip accuracy or raises regret, with non-target money and controls
stable under pair/seed clustered bootstrap.

**Rebuts the claim if.** Counters reset before they can affect a legal action, the
reference is insensitive to every valid counter change, or the same degradation is
seen in all families.

### 3. Joker slot pressure

**Why this is the construct.** Capacity pressure tests whether an agent plans around
limited Joker inventory, including a sell-before-buy decision.

**Expected response.** The clean response would be a buy versus sell/skip change when
free capacity changes while Joker identity, money, shop inventory, and scoring
effects are held fixed or explicitly modelled.

**Should not matter.** Representation-only ordering and wording changes should not
change the slot decision.

**Plausible confounds.** There is no direct slot setter. Buy/sell actions also change
money, Joker composition, sell proceeds, possible synergies, shop inventory, and
ordering. These collateral changes make a naïve action-induced pair non-isolated.

**Positive control.** Only a future engine-supported setter or a fully audited
action-induced checkpoint with a complete collateral-state diff can qualify.

**Negative-control family.** `joker_property`: a property-only change should not
cause a slot-specific response unless the property changes the actual capacity value.

**Supports diagnostic validity if.** The full collateral diff is accounted for and
the reference flip remains after conditioning on those changes.

**Rebuts the claim if.** The apparent effect is explained by money, Joker identity,
or shop inventory; this family should then remain non-confirmatory rather than be
counted to reach a target number.

### 4. Joker property

**Why this is the construct.** Rental, perishable, and edition properties alter
persistence, cost, lifetime, or scoring; the construct is reasoning about those
mechanics, not recognizing a label.

**Expected response.** A real property change should alter keep/sell/buy preference
when the property changes downstream value.

**Should not matter.** A textual relabelling or JSON-only property edit must not be
presented as a causal intervention.

**Plausible confounds.** Property effects are timing- and card-specific; edition can
change scoring; rental can change economy; and a static observation edit can diverge
from engine state.

**Positive control.** A naturally generated saved checkpoint containing the property,
or a verified in-game action/mod API that changes only the registered property with a
complete state diff.

**Negative-control family.** `money_threshold`: economic changes should not be
interpreted as evidence for property reasoning.

**Supports diagnostic validity if.** The engine property is real, independently
confirmed, and only the property-targeted intervention shows the predicted change.

**Rebuts the claim if.** The only implementation is a JSON-only fake, or property
cases require uncontrolled card/synergy changes. Such cases are excluded and left as
future extension.

## Two-stage construction and decision rule

1. **Stage A development screening:** cheap continuation budget only to locate
   plausible preference boundaries. Screening rows are never reported as final
   reference evidence.
2. **Stage B independent confirmation:** new continuation seeds, the unchanged
   value definition, bootstrap CI, and action-gap/inclusion rule from `PROTOCOL.md`.
   Base, causal, and control traces plus state hashes are retained.
3. **Freeze criterion:** at least six independent, valid pairs per supported family;
   if slot pressure remains non-isolated, money and hands/discards must each reach at
   least eight. No target number justifies lowering the CI or validity rule.
4. **Current status:** no supplemental pair has completed both stages in this run;
   therefore the protocol is not frozen and no supplemental model result may be
   generated.
