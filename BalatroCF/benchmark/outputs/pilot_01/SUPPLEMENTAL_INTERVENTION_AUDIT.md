# Supplemental intervention audit

## Material Passport

- Artifact type: runtime feasibility audit
- Verification status: ANALYZED
- Provenance: disposable real-RPC audit; no frozen case changes

Audit date: 2026-09-13. No frozen case or protocol was changed.

| family | engine-level support | evidence / current status | decision |
|---|---|---|---|
| money threshold | confirmed | Existing real-RPC dev audit changed live engine money 7→8 with exactly `$.money`; causal/control hashes behaved as expected. | eligible for supplemental mining |
| hands/discards resource | confirmed at RPC setter level | On disposable seed `SUPP-AUDIT-20260913`, `set_values(hands=1)` and `set_values(discards=1)` returned live states with the requested counters and new state hashes. This is engine state, not observation-only. | eligible, subject to shop/round-state validation |
| joker slot pressure | conditional | No direct `set_values` field for joker slots. It can be created through real buy/sell actions and saved checkpoints, but a pair must verify slot count and preserve joker identity/side effects. | eligible only via action-induced checkpoints |
| joker property | branch construction declared | `set_values` has no property setter, but the exact installed OpenRPC/`add.lua` accepts Joker `edition`, `eternal`, `perishable`, and `rental`. | live common-parent branch and purity audit required |

The audit therefore supports mining money after runtime recovery, requires an extra persistence gate for hands/discards, keeps slot pressure non-confirmatory, and reopens Joker property as a possible `add`-based branch construction. JSON-only property edits remain excluded.

## 2026-09-15 supplemental gate review

The evidence above is real-RPC feasibility evidence, not a frozen supplemental
dataset. The disposable audit proved that `set(hands=1)` and `set(discards=1)` can
change the returned live state, but it did not complete the required downstream
play/discard transition and save/load persistence check after the RPC service became
unavailable. Accordingly, hands/discards remain **candidate-eligible but not
Stage-B-confirmed**.

The money evidence proves a live `$.money` change (7→8) in a prior development run.
It does not by itself prove a supplemental preference flip; new candidates must
separate “buy became legal” from “the same legal actions changed preference.”

No direct engine setter exists for Joker capacity or rental/perishable/edition.
However, the installed OpenRPC document (SHA-256
`FA8FE0559B3EFA1155DCFCE2152F6A6D90486AF6CE081BB92720FD7CBDC52FBE`) and
`add.lua` explicitly accept a Joker key plus `edition`, `eternal`, `perishable`, and
`rental`. This permits a possible common-parent branch construction, but the current
RPC outage prevented live add/reload/diff verification. Property is therefore
**provisionally supported by the installed API, not yet engine-validated**. Slot
pressure remains conditional on a fully audited buy/sell construction.

The service recovery attempts on 2026-09-14/15 used the project-cached BalatroBot
environment and logged repeated 30-second health-check failures. No fixture or JSON-
only intervention was substituted. The machine-readable evidence is retained in
`runtime_audit_20260913.json`; no supplemental pair was frozen from it.

## Current family decisions

| Family | Engine-level feasibility | Downstream validity | Final pairs frozen in `supplemental_diagnostic_v1` |
|---|---|---|---:|
| money/economic | Yes (real `money` setter) | Not yet independently screened/confirmed for H3 | 0 |
| hands/discards | Yes at setter return; persistence still unverified | Pending real RPC replay | 0 |
| joker slot pressure | Only action-induced | Collateral changes not yet isolated | 0; `NOT_CONFIRMATORY_READY` |
| joker property | `add` declares edition/eternal/perishable/rental | Live common-parent branch and state-diff purity not yet run | 0; provisional, not `ENGINE_VALIDATED` |

**Overall status:** `REVISE_SUPPLEMENTAL_DESIGN`. The construct map and leakage audit
are complete, but the engine and Stage-B reference gates are not complete. No model
run, ablation run, or H3 confirmatory claim is permitted.
