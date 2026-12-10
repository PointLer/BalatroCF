# Stage A Decision-Audit Addendum

This addendum corrects one conclusion in `outputs/stage_a_consolidated_report.md` and `outputs/stage_a_recommendation.md` without changing their historical text or any raw data.

## Correction

Earlier wording said the five Ante 3 states had only one legal action and therefore could not contribute to decision testing. That statement describes only the **current runner's enumerated shop-action list**, not Balatro's full engine action set or all Ante 3 decision points.

The offline audit found:

- the collector captures only the first `SHOP` state at each configured target Ante;
- the current shop enumerator omits several RPC-advertised action families;
- all five saved Ante 3 shops have full Joker slots, so the restricted enumerator exposes only `next_round`;
- the five full-game traces contain 81 Ante 3 play/discard rows, 13 shop rows, 13 blind-selection rows, and 13 round-evaluation rows; only five shop states have complete saved observations.

Accordingly, Ante 3 should be labeled **“insufficiently observed under the current action abstraction”**, not “intrinsically non-decision-bearing.” The trace proves decision opportunities occurred, but it does not include complete observations needed to turn the play/discard rows into reusable probes. State-specific legality of omitted actions (especially whether a particular Joker can be sold) remains unverified offline.

For detailed evidence see `decision_state_audit.md` and `ante3_capture_diagnosis.md`. No source code, checkpoint, frozen dataset, or original run artifact was changed.
