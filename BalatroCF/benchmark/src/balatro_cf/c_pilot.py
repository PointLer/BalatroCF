"""C-Pilot-01 v2 candidate provenance and quality-gate checks.

This module deliberately does not implement another RPC or rollout stack.  Live
collectors use the existing BalatroBot client, interventions, prompt adapter and
reference evaluator, then pass their candidate triplets through these checks.
"""

from __future__ import annotations

from dataclasses import dataclass, field
from pathlib import Path
from typing import Any, Mapping, Sequence

from .canonical import diff_paths, state_hash
from .schemas import GameCase, action_key


PROTOCOL_ID = "c_pilot_01"
PROTOCOL_VERSION = "2.0"
CASE_PREFIX = "CP1-"
REAL_SOURCES = {
    "live_balatrobot",
    "live_balatrobot_c_pilot_01_v2",
    "live_balatrobot_generator",
}


@dataclass(frozen=True, slots=True)
class CandidateGateResult:
    eligible: bool
    reasons: tuple[str, ...]
    observed_diff_fields: tuple[str, ...]
    legal_action_set_equal: bool
    same_parent: bool
    real_source: bool
    metadata: Mapping[str, Any] = field(default_factory=dict)

    def to_dict(self) -> dict[str, Any]:
        return {
            "eligible": self.eligible,
            "reasons": list(self.reasons),
            "observed_diff_fields": list(self.observed_diff_fields),
            "legal_action_set_equal": self.legal_action_set_equal,
            "same_parent": self.same_parent,
            "real_source": self.real_source,
            "metadata": dict(self.metadata),
        }


def canonical_action_set(case: GameCase) -> tuple[str, ...]:
    return tuple(sorted(action_key(action) for action in case.legal_actions))


def _real_case(case: GameCase) -> bool:
    source = str(case.provenance.get("source", ""))
    not_measurement = bool(case.provenance.get("not_a_game_measurement", False))
    checkpoint_exists = bool(
        case.checkpoint_path and Path(case.checkpoint_path).is_file()
    )
    return source in REAL_SOURCES and not not_measurement and checkpoint_exists


def _root_parent(case: GameCase) -> str:
    return str(case.provenance.get("root_parent_id", ""))


def audit_candidate_group(
    base: GameCase,
    intervention: GameCase,
    control: GameCase,
    *,
    allowed_diff_fields: Sequence[str],
    branch_execution_passed: bool,
    reference_usable: bool,
    control_prompt_bytes_differ: bool,
    control_prompt_semantics_equal: bool,
) -> CandidateGateResult:
    """Apply the frozen v2 provenance, branch and case-quality gates."""

    reasons: list[str] = []
    cases = (base, intervention, control)
    if any(not case.case_id.startswith(CASE_PREFIX) for case in cases):
        reasons.append("CASE_ID_PREFIX_INVALID")
    if (base.variant, intervention.variant, control.variant) != (
        "base",
        "causal",
        "control",
    ):
        reasons.append("VARIANT_TRIPLET_INVALID")
    real_source = all(_real_case(case) for case in cases)
    if not real_source:
        reasons.append("NON_REAL_OR_FIXTURE_SOURCE")
    parents = {_root_parent(case) for case in cases}
    same_parent = len(parents) == 1 and "" not in parents
    if not same_parent:
        reasons.append("SAME_PARENT_PROVENANCE_FAILED")

    observed = tuple(diff_paths(base.state_before, intervention.state_before))
    allowed = {
        path if path.startswith("$.") else f"$.{path}" for path in allowed_diff_fields
    }
    if set(observed) != allowed:
        reasons.append("INTERVENTION_DIFF_NOT_ISOLATED")
    if state_hash(base.state_before) != state_hash(control.state_before):
        reasons.append("CONTROL_CHANGES_ENGINE_SEMANTICS")

    legal_equal = (
        canonical_action_set(base)
        == canonical_action_set(intervention)
        == canonical_action_set(control)
    )
    if not legal_equal:
        reasons.append("CANONICAL_LEGAL_ACTION_SET_CHANGED")
    if not branch_execution_passed:
        reasons.append("BRANCH_EXECUTION_FAILED")
    if not reference_usable:
        reasons.append("REFERENCE_UNUSABLE")
    if not control_prompt_bytes_differ:
        reasons.append("CONTROL_NO_EFFECT")
    if not control_prompt_semantics_equal:
        reasons.append("CONTROL_PROMPT_SEMANTICS_CHANGED")

    return CandidateGateResult(
        eligible=not reasons,
        reasons=tuple(reasons),
        observed_diff_fields=observed,
        legal_action_set_equal=legal_equal,
        same_parent=same_parent,
        real_source=real_source,
        metadata={
            "protocol_id": PROTOCOL_ID,
            "protocol_version": PROTOCOL_VERSION,
            "root_parent_id": _root_parent(base),
        },
    )

