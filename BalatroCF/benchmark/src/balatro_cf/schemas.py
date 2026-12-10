from __future__ import annotations

from dataclasses import asdict, dataclass, field
from typing import Any, Mapping


VALID_VARIANTS = {"base", "causal", "control"}
VALID_SPLITS = {"dev", "test", "exploratory"}
VALID_DIRECTIONS = {"baseline", "flip", "invariant", "exploratory"}


def _mapping(value: Mapping[str, Any] | None) -> dict[str, Any]:
    return dict(value or {})


@dataclass(frozen=True, slots=True)
class ActionSpec:
    """Provider-neutral action emitted by an agent and executed by BalatroBot."""

    action: str
    arguments: dict[str, Any] = field(default_factory=dict)

    @classmethod
    def from_dict(cls, data: Mapping[str, Any]) -> "ActionSpec":
        action = data.get("action", data.get("name"))
        if not action:
            raise ValueError("action is required")
        arguments = data.get("arguments", data.get("args", {}))
        if not isinstance(arguments, Mapping):
            raise ValueError("action arguments must be a mapping")
        return cls(action=str(action), arguments=dict(arguments))

    def to_dict(self) -> dict[str, Any]:
        return asdict(self)


@dataclass(slots=True)
class GameCase:
    """One independently scoreable decision state.

    A counterfactual triplet shares ``pair_id`` and contains one base, one causal,
    and one representation-only control case.
    """

    case_id: str
    pair_id: str
    variant: str
    checkpoint_hash: str
    seed: str
    ante: int
    round: int
    state_before: dict[str, Any]
    legal_actions: list[ActionSpec]
    intervention_type: str
    intervention_delta: dict[str, Any]
    reference_action_values: dict[str, float]
    expected_direction: str
    tags: list[str]
    split: str
    ambiguity_flag: bool = False
    checkpoint_path: str | None = None
    provenance: dict[str, Any] = field(default_factory=dict)

    @classmethod
    def from_dict(cls, data: Mapping[str, Any]) -> "GameCase":
        return cls(
            case_id=str(data["case_id"]),
            pair_id=str(data["pair_id"]),
            variant=str(data["variant"]),
            checkpoint_hash=str(data["checkpoint_hash"]),
            seed=str(data["seed"]),
            ante=int(data["ante"]),
            round=int(data["round"]),
            state_before=_mapping(data.get("state_before")),
            legal_actions=[
                ActionSpec.from_dict(item) for item in data.get("legal_actions", [])
            ],
            intervention_type=str(data.get("intervention_type", "none")),
            intervention_delta=_mapping(data.get("intervention_delta")),
            reference_action_values={
                str(key): float(value)
                for key, value in _mapping(
                    data.get("reference_action_values")
                ).items()
            },
            expected_direction=str(data.get("expected_direction", "exploratory")),
            tags=[str(item) for item in data.get("tags", [])],
            split=str(data.get("split", "exploratory")),
            ambiguity_flag=bool(data.get("ambiguity_flag", False)),
            checkpoint_path=(
                str(data["checkpoint_path"])
                if data.get("checkpoint_path") is not None
                else None
            ),
            provenance=_mapping(data.get("provenance")),
        )

    def validate(self, require_reference: bool = True) -> None:
        if self.variant not in VALID_VARIANTS:
            raise ValueError(f"{self.case_id}: invalid variant {self.variant!r}")
        if self.split not in VALID_SPLITS:
            raise ValueError(f"{self.case_id}: invalid split {self.split!r}")
        if self.expected_direction not in VALID_DIRECTIONS:
            raise ValueError(
                f"{self.case_id}: invalid expected_direction {self.expected_direction!r}"
            )
        if not self.case_id or not self.pair_id or not self.seed:
            raise ValueError(f"{self.case_id}: identifiers and seed are required")
        if self.ante < 1 or self.round < 0:
            raise ValueError(f"{self.case_id}: ante/round are out of range")
        if not self.legal_actions:
            raise ValueError(f"{self.case_id}: legal_actions cannot be empty")
        if len({action_key(item) for item in self.legal_actions}) != len(
            self.legal_actions
        ):
            raise ValueError(f"{self.case_id}: legal_actions contain duplicates")
        if not self.tags:
            raise ValueError(f"{self.case_id}: at least one tag is required")
        if require_reference:
            legal = {action_key(item) for item in self.legal_actions}
            missing = legal - set(self.reference_action_values)
            extra = set(self.reference_action_values) - legal
            if missing or extra:
                raise ValueError(
                    f"{self.case_id}: reference/action mismatch; "
                    f"missing={sorted(missing)}, extra={sorted(extra)}"
                )
            for key, value in self.reference_action_values.items():
                if not 0.0 <= value <= 1.0:
                    raise ValueError(
                        f"{self.case_id}: reference value for {key} must be in [0, 1]"
                    )

    def to_dict(self) -> dict[str, Any]:
        data = asdict(self)
        data["legal_actions"] = [item.to_dict() for item in self.legal_actions]
        return data


@dataclass(slots=True)
class DecisionRun:
    case_id: str
    run_id: str
    agent_id: str
    repeat_index: int
    source: str
    chosen_action: ActionSpec | None
    raw_response: str = ""
    tokens: int = 0
    latency_seconds: float = 0.0
    estimated_cost_usd: float = 0.0
    error: str | None = None
    model_config: dict[str, Any] = field(default_factory=dict)

    @classmethod
    def from_dict(cls, data: Mapping[str, Any]) -> "DecisionRun":
        chosen = data.get("chosen_action")
        return cls(
            case_id=str(data["case_id"]),
            run_id=str(data["run_id"]),
            agent_id=str(data["agent_id"]),
            repeat_index=int(data.get("repeat_index", 0)),
            source=str(data.get("source", "unknown")),
            chosen_action=(ActionSpec.from_dict(chosen) if chosen else None),
            raw_response=str(data.get("raw_response", "")),
            tokens=int(data.get("tokens", 0)),
            latency_seconds=float(data.get("latency_seconds", 0.0)),
            estimated_cost_usd=float(data.get("estimated_cost_usd", 0.0)),
            error=(str(data["error"]) if data.get("error") else None),
            model_config=_mapping(data.get("model_config")),
        )

    def to_dict(self) -> dict[str, Any]:
        data = asdict(self)
        data["chosen_action"] = (
            self.chosen_action.to_dict() if self.chosen_action else None
        )
        return data


def action_key(action: ActionSpec) -> str:
    """Stable key used by data files and reference-value maps."""

    import json

    arguments = json.dumps(
        action.arguments, ensure_ascii=False, sort_keys=True, separators=(",", ":")
    )
    return f"{action.action}:{arguments}"
