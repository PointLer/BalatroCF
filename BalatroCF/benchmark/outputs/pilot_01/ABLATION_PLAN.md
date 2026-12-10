# Controlled ablation plan

## Material Passport

- Artifact type: pre-registered prompt-ablation plan
- Verification status: ANALYZED (not run)
- Provenance: frozen main benchmark; ablation adapter is prospective and separate

## Decision after leakage audit

`TARGETED_ABLATION_NOT_CLEAN`

This file supersedes the earlier economy-mask sketch. The frozen system prompt has no
isolated economic-planning sentence to remove, while the observation and legal-action
list redundantly encode affordability. Masking `money` and prices alone leaves the
presence/absence of `buy` as a threshold cue; masking that cue changes the action
interface and is no longer the frozen task. Therefore no ablated Agent run is
pre-registered or executed in this phase.

## Prospective fallback (not executed)

If a future supplemental hands/discards set passes its engine-persistence and
equal-legal-action audits, the following separate experiment may be registered:

- **Base model:** Qwen2.5-7B, same runtime and temperature 0.
- **Exact modification:** mask only `round.hands_left` and/or `round.discards_left`
  with a documented neutral sentinel; retain all other fields and the same action
  list. This is an observation/information ablation, not an internal capability
  ablation.
- **Target family:** hands/discards resource.
- **Negative-control families:** money/economic and representation controls.
- **Primary metrics:** paired Δ causal-flip accuracy and Δ normalized regret.
- **Secondary metrics:** Δ invariance error, Δ Reliability@3, parse/illegal rate,
  tokens, latency.
- **Expected direction:** target-family flip accuracy decreases and regret increases;
  non-target changes are smaller and their clustered CI includes zero.
- **Statistical test:** pair- and seed-clustered paired bootstrap with identical
  resampling indices for ablated/unablated runs; no independent treatment of
  base/causal/control or repeats.
- **Pass criterion:** `Δ_target - mean(Δ_controls)` has a directional 95% bootstrap
  interval excluding zero, with no material increase in parse/illegal failures.
- **Failure interpretation:** comparable drops across families imply general
  information/prompt damage; no target drop implies redundant cues or an inactive
  intervention; a legal-action mismatch invalidates the ablation.

The prospective fallback can only be activated after a new supplemental protocol
freeze and checksum. It cannot alter the main 12-pair benchmark or retroactively
change Main Pilot conclusions.
