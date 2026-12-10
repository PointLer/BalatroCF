"""Decision-driven, two-level capture for versioned Stage A.5 runs."""

from __future__ import annotations

import hashlib
import json
import re
import time
from dataclasses import dataclass
from datetime import datetime, timezone
from pathlib import Path
from typing import Any, Iterable

from .action_space import (
    ACTION_SPACE_VERSION,
    OBSERVATION_VERSION_STAGE_A5,
    ActionAssessment,
    ActionStatus,
    assess_action,
    classify_decision,
    enumerate_action_assessments,
    semantic_state_hash,
    stage_a5_observation,
)
from .canonical import state_hash
from .rpc import BalatroBotClient
from .schemas import ActionSpec, action_key


def _safe_name(value: str) -> str:
    return re.sub(r"[^A-Za-z0-9_.-]+", "_", value).strip("._")[:80] or "root"


def _write_json(path: Path, value: Any) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(value, ensure_ascii=False, indent=2, sort_keys=True), encoding="utf-8")


def _append_jsonl(path: Path, value: dict[str, Any]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("a", encoding="utf-8") as handle:
        handle.write(json.dumps(value, ensure_ascii=False, sort_keys=True) + "\n")
        handle.flush()


class StratifiedCheckpointSampler:
    """Keep the first state in each phase/Ante/action-category bucket, up to a cap."""

    def __init__(self, max_checkpoints_per_root: int = 4) -> None:
        if max_checkpoints_per_root < 0:
            raise ValueError("max_checkpoints_per_root must be non-negative")
        self.max_checkpoints_per_root = max_checkpoints_per_root
        self._seen: dict[str, set[tuple[int, str, tuple[str, ...]]]] = {}
        self._counts: dict[str, int] = {}

    def select(self, root_id: str, *, ante: int, phase: str, categories: Iterable[str]) -> bool:
        bucket = (ante, phase, tuple(sorted(set(categories))))
        seen = self._seen.setdefault(root_id, set())
        count = self._counts.get(root_id, 0)
        if bucket in seen or count >= self.max_checkpoints_per_root:
            return False
        seen.add(bucket)
        self._counts[root_id] = count + 1
        return True


@dataclass(frozen=True, slots=True)
class DecisionCaptureHandle:
    state_id: str
    root_id: str
    root_id_hash: str
    seed: str | None
    policy_id: str
    ante: int
    round: int
    phase: str
    terminal: bool
    semantic_hash: str
    observation_path: str
    engine_state_path: str
    checkpoint_path: str | None
    started_at: float
    started_wall_time: str
    assessments: tuple[ActionAssessment, ...]


class DecisionTraceRecorder:
    """Save visible and engine state separately, with optional stratified checkpoints.

    ``begin`` is called before the policy chooses. It writes the complete
    Agent-visible observation first, then a separate engine-state copy. The
    caller must call ``finish`` after action execution (or error) to append the
    selection and successor provenance.
    """

    def __init__(
        self,
        output_dir: str | Path,
        *,
        environment_version: str,
        policy_version: str,
        sampler: StratifiedCheckpointSampler | None = None,
        rpc_methods: Iterable[str] | None = None,
        engine_verified_pairs: set[tuple[str, str]] | frozenset[tuple[str, str]] = frozenset(),
    ) -> None:
        self.output_dir = Path(output_dir)
        self.environment_version = environment_version
        self.policy_version = policy_version
        self.sampler = sampler or StratifiedCheckpointSampler()
        self.rpc_methods = rpc_methods
        self.engine_verified_pairs = engine_verified_pairs
        self.manifest_path = self.output_dir / "decision_trace_manifest.jsonl"
        self._pending: dict[str, DecisionCaptureHandle] = {}

    def begin(
        self,
        *,
        client: BalatroBotClient | None,
        raw_state: dict[str, Any],
        proposed_actions: Iterable[ActionSpec],
        root_id: str,
        seed: str | None = None,
        policy_id: str,
        step: int,
        terminal: bool = False,
    ) -> DecisionCaptureHandle:
        started = time.perf_counter()
        proposed_actions = list(proposed_actions)
        observation = stage_a5_observation(raw_state)
        sem_hash = semantic_state_hash(raw_state)
        root_token = hashlib.sha256(root_id.encode("utf-8")).hexdigest()[:12]
        state_id = f"{root_token}-step{step:04d}-{sem_hash[:12]}"
        observation_path = self.output_dir / "observations" / f"{state_id}.json"
        engine_state_path = self.output_dir / "engine_states" / f"{state_id}.json"
        _write_json(observation_path, observation)
        _write_json(engine_state_path, raw_state)

        if str(raw_state.get("state", "")) == "SHOP":
            assessments = enumerate_action_assessments(
                raw_state,
                **({"rpc_methods": self.rpc_methods} if self.rpc_methods is not None else {}),
                engine_verified_pairs=self.engine_verified_pairs,
            )
            assessed_keys = {action_key(item.action) for item in assessments}
        else:
            assessments = [
                assess_action(
                    raw_state,
                    action,
                    **({"rpc_methods": self.rpc_methods} if self.rpc_methods is not None else {}),
                    engine_verified_pairs=self.engine_verified_pairs,
                )
                for action in proposed_actions
            ]
            assessed_keys = {action_key(item.action) for item in assessments}
        # Preserve evidence for any action provider-specific item.
        for action in proposed_actions:
            if action_key(action) not in assessed_keys:
                assessments.append(
                    assess_action(
                        raw_state,
                        action,
                        **({"rpc_methods": self.rpc_methods} if self.rpc_methods is not None else {}),
                        engine_verified_pairs=self.engine_verified_pairs,
                    )
                )
        categories = [item.category for item in assessments if item.agent_selectable]
        phase = str(raw_state.get("state", ""))
        ante = int(raw_state.get("ante_num", 0) or 0)
        checkpoint_path: Path | None = None
        if not terminal and self.sampler.select(root_id, ante=ante, phase=phase, categories=categories):
            checkpoint_path = self.output_dir / "checkpoints" / _safe_name(root_id) / f"{state_id}.jkr"
            if client is not None:
                checkpoint_path.parent.mkdir(parents=True, exist_ok=True)
                client.save(checkpoint_path)
            else:
                checkpoint_path = None

        handle = DecisionCaptureHandle(
            state_id=state_id,
            root_id=root_id,
            root_id_hash=root_token,
            seed=seed,
            policy_id=policy_id,
            ante=ante,
            round=int(raw_state.get("round_num", 0) or 0),
            phase=phase,
            terminal=terminal,
            semantic_hash=sem_hash,
            observation_path=str(observation_path),
            engine_state_path=str(engine_state_path),
            checkpoint_path=str(checkpoint_path) if checkpoint_path else None,
            started_at=started,
            started_wall_time=datetime.now(timezone.utc).isoformat(),
            assessments=tuple(assessments),
        )
        self._pending[state_id] = handle
        return handle

    def finish(
        self,
        handle: DecisionCaptureHandle,
        *,
        selected_action: ActionSpec | None,
        successor_state: dict[str, Any] | None,
        rpc_seconds: float | None,
        decision_seconds: float | None,
        error: str | None = None,
    ) -> dict[str, Any]:
        if handle.state_id not in self._pending:
            raise ValueError(f"no pending decision capture for {handle.state_id}")
        self._pending.pop(handle.state_id)
        selected_key = action_key(selected_action) if selected_action else None
        selected_assessment = next(
            (item for item in handle.assessments if selected_key and action_key(item.action) == selected_key),
            None,
        )
        accepted = [item for item in handle.assessments if item.agent_selectable]
        record = {
            "state_id": handle.state_id,
            "root_id": handle.root_id,
            "root_id_hash": handle.root_id_hash,
            "seed": handle.seed,
            "policy_id": handle.policy_id,
            "collector_policy": handle.policy_id,
            "policy_version": self.policy_version,
            "environment_version": self.environment_version,
            "action_space_version": ACTION_SPACE_VERSION,
            "observation_version": OBSERVATION_VERSION_STAGE_A5,
            "ante": handle.ante,
            "round": handle.round,
            "phase": handle.phase,
            "decision_type": classify_decision(handle.assessments, terminal=handle.terminal).value,
            "observation_path": handle.observation_path,
            "engine_state_path": handle.engine_state_path,
            "semantic_state_hash": handle.semantic_hash,
            "legal_action_categories": sorted({item.category for item in accepted}),
            "legal_action_count": len(accepted),
            "rule_validated_action_count": sum(item.status == ActionStatus.RULE_VALIDATED for item in handle.assessments),
            "engine_verified_action_count": sum(item.status == ActionStatus.ENGINE_VERIFIED for item in handle.assessments),
            "agent_selectable_action_count": len(accepted),
            "candidate_action_count": sum(item.status == ActionStatus.CANDIDATE for item in handle.assessments),
            "rejected_action_count": sum(item.status == ActionStatus.REJECTED for item in handle.assessments),
            "action_verification_status": selected_assessment.status.value if selected_assessment else ("TERMINAL" if handle.terminal else "UNVERIFIED_OR_NOT_SELECTED"),
            "selected_action": selected_action.to_dict() if selected_action else None,
            "selected_action_reason": selected_assessment.reason if selected_assessment else None,
            "successor_state_hash": semantic_state_hash(successor_state) if successor_state is not None else None,
            "checkpoint_path": handle.checkpoint_path,
            "restore_status": "NOT_TESTED_IN_CAPTURE",
            "rpc_time": rpc_seconds,
            "decision_time": decision_seconds,
            "wall_time": time.perf_counter() - handle.started_at,
            "capture_and_action_wall_time": time.perf_counter() - handle.started_at,
            "started_wall_time": handle.started_wall_time,
            "error": error,
        }
        # Caller supplies identity/position metadata without exposing it to the policy.
        _append_jsonl(self.manifest_path, record)
        return record
