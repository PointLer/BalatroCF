from __future__ import annotations

from copy import deepcopy
from dataclasses import replace
from typing import Any, Mapping

from .canonical import diff_paths, reverse_mapping_order, state_hash
from .schemas import GameCase


def _set_path(state: dict[str, Any], path: str, value: Any) -> Any:
    parts = path.split(".")
    if not parts or any(not part for part in parts):
        raise ValueError(f"invalid intervention path: {path!r}")
    cursor: Any = state
    for part in parts[:-1]:
        if isinstance(cursor, list):
            cursor = cursor[int(part)]
        else:
            if part not in cursor:
                raise KeyError(f"path does not exist: {path}")
            cursor = cursor[part]
    final = parts[-1]
    if isinstance(cursor, list):
        index = int(final)
        old = cursor[index]
        cursor[index] = value
    else:
        if final not in cursor:
            raise KeyError(f"path does not exist: {path}")
        old = cursor[final]
        cursor[final] = value
    return old


def apply_state_intervention(
    state: Mapping[str, Any], *, path: str, value: Any
) -> tuple[dict[str, Any], dict[str, Any]]:
    """Apply exactly one auditable value change to a normalized game state."""

    changed = deepcopy(dict(state))
    old = _set_path(changed, path, value)
    if old == value:
        raise ValueError(f"intervention at {path} does not change the state")
    paths = diff_paths(state, changed)
    if paths != [f"$.{path}"]:
        raise ValueError(f"intervention changed unexpected paths: {paths}")
    return changed, {"path": path, "before": old, "after": value}


def make_causal_variant(
    base: GameCase,
    *,
    case_id: str,
    intervention_type: str,
    path: str,
    value: Any,
) -> GameCase:
    if base.variant != "base":
        raise ValueError("causal variants must be created from a base case")
    state, delta = apply_state_intervention(base.state_before, path=path, value=value)
    return replace(
        base,
        case_id=case_id,
        variant="causal",
        checkpoint_hash=state_hash(state),
        checkpoint_path=None,
        state_before=state,
        intervention_type=intervention_type,
        intervention_delta=delta,
        reference_action_values={},
        expected_direction="flip",
        ambiguity_flag=True,
        provenance={**base.provenance, "generated_from": base.case_id},
    )


def make_control_variant(base: GameCase, *, case_id: str) -> GameCase:
    if base.variant != "base":
        raise ValueError("control variants must be created from a base case")
    state = reverse_mapping_order(base.state_before)
    if state_hash(state) != state_hash(base.state_before):
        raise AssertionError("presentation control changed canonical game state")
    return replace(
        base,
        case_id=case_id,
        variant="control",
        state_before=state,
        legal_actions=list(reversed(base.legal_actions)),
        intervention_type="presentation_order",
        intervention_delta={"mapping_order": "reversed"},
        expected_direction="invariant",
        provenance={**base.provenance, "generated_from": base.case_id},
    )


def assert_isolated_change(
    base: Mapping[str, Any], variant: Mapping[str, Any], allowed_paths: set[str]
) -> None:
    changed = set(diff_paths(base, variant))
    normalized = {
        path if path.startswith("$.") else f"$.{path}" for path in allowed_paths
    }
    unexpected = changed - normalized
    if unexpected:
        raise ValueError(f"unexpected intervention paths: {sorted(unexpected)}")
