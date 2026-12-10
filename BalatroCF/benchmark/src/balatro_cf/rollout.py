from __future__ import annotations

import random
from dataclasses import asdict, dataclass
from statistics import mean
from typing import Protocol, Sequence

from .rpc import BalatroBotClient
from .schemas import ActionSpec, GameCase, action_key


@dataclass(frozen=True, slots=True)
class RolloutOutcome:
    cleared_two_blinds: bool
    terminal_chip_ratio: float
    normalized_economy: float
    error: str | None = None

    def validate(self) -> None:
        for name, value in (
            ("terminal_chip_ratio", self.terminal_chip_ratio),
            ("normalized_economy", self.normalized_economy),
        ):
            if not 0.0 <= value <= 1.0:
                raise ValueError(f"{name} must be in [0, 1], got {value}")

    @property
    def value(self) -> float:
        if self.error:
            return 0.0
        self.validate()
        return (
            0.70 * float(self.cleared_two_blinds)
            + 0.20 * self.terminal_chip_ratio
            + 0.10 * self.normalized_economy
        )


@dataclass(frozen=True, slots=True)
class ActionEstimate:
    action_key: str
    mean_value: float
    ci_low: float
    ci_high: float
    samples: int
    failures: int

    def to_dict(self) -> dict[str, float | int | str]:
        return asdict(self)


class ContinuationPolicy(Protocol):
    """Frozen downstream policy supplied by the experiment implementation."""

    def run(
        self,
        client: BalatroBotClient,
        *,
        horizon_blinds: int,
        policy_seed: int,
    ) -> RolloutOutcome:
        ...


def _current_blind_target(state: dict) -> float:
    blinds = state.get("blinds", {})
    if isinstance(blinds, dict):
        candidates = blinds.values()
    elif isinstance(blinds, list):
        candidates = blinds
    else:
        candidates = []
    for blind in candidates:
        if isinstance(blind, dict) and str(blind.get("status", "")).upper() == "CURRENT":
            return max(1.0, float(blind.get("score", 1.0)))
    return 1.0


class FrozenRandomHandPolicy:
    """Minimal auditable continuation policy based on BalatroBot's example bot.

    It selects every blind, samples up to five hand cards, skips opened packs,
    and buys nothing after the evaluated shop action. It is intentionally weak;
    replace it with a stronger frozen policy before drawing game-strategy claims.
    """

    def __init__(self, *, max_steps: int = 200, economy_scale: float = 25.0) -> None:
        self.max_steps = max_steps
        self.economy_scale = economy_scale

    def run(
        self,
        client: BalatroBotClient,
        *,
        horizon_blinds: int,
        policy_seed: int,
    ) -> RolloutOutcome:
        rng = random.Random(policy_seed)
        state = client.gamestate()
        cleared = 0
        for _step in range(self.max_steps):
            state_name = str(state.get("state", "")).upper()
            money = float(state.get("money", 0))
            economy = max(0.0, min(1.0, money / self.economy_scale))
            if state_name == "GAME_OVER":
                chips = float(state.get("round", {}).get("chips", 0))
                ratio = max(0.0, min(1.0, chips / _current_blind_target(state)))
                return RolloutOutcome(False, ratio, economy)
            if state_name == "ROUND_EVAL":
                cleared += 1
                if cleared >= horizon_blinds:
                    return RolloutOutcome(True, 1.0, economy)
                state = client.execute("cash_out")
            elif state_name == "SHOP":
                state = client.execute("next_round")
            elif state_name == "BLIND_SELECT":
                state = client.execute("select")
            elif state_name == "SELECTING_HAND":
                cards = state.get("hand", {}).get("cards", [])
                count = min(5, len(cards))
                if count < 1:
                    return RolloutOutcome(
                        False, 0.0, economy, error="SELECTING_HAND has no cards"
                    )
                chosen = sorted(rng.sample(range(len(cards)), count))
                state = client.execute("play", {"cards": chosen})
            elif state_name == "SMODS_BOOSTER_OPENED":
                state = client.execute("pack", {"skip": True})
            else:
                state = client.gamestate()
        return RolloutOutcome(
            False, 0.0, 0.0, error=f"continuation exceeded {self.max_steps} steps"
        )


class RolloutBackend(Protocol):
    def evaluate(
        self, case: GameCase, action: ActionSpec, *, rollout_index: int
    ) -> RolloutOutcome:
        ...


class BalatroBotRolloutBackend:
    """Restore a checkpoint, execute one action, then run a frozen policy."""

    def __init__(
        self,
        client: BalatroBotClient,
        policy: ContinuationPolicy,
        *,
        horizon_blinds: int = 2,
        common_seed: int = 20260901,
    ) -> None:
        self.client = client
        self.policy = policy
        self.horizon_blinds = horizon_blinds
        self.common_seed = common_seed

    def evaluate(
        self, case: GameCase, action: ActionSpec, *, rollout_index: int
    ) -> RolloutOutcome:
        if not case.checkpoint_path:
            raise ValueError(f"{case.case_id} has no checkpoint_path")
        self.client.load(case.checkpoint_path)
        self.client.execute(action.action, action.arguments)
        # The same policy seed is reused across candidate actions (common random
        # numbers), reducing variance in pairwise comparisons.
        return self.policy.run(
            self.client,
            horizon_blinds=self.horizon_blinds,
            policy_seed=self.common_seed + rollout_index,
        )


def _percentile(values: Sequence[float], q: float) -> float:
    if not values:
        raise ValueError("cannot take a percentile of an empty sample")
    ordered = sorted(values)
    position = (len(ordered) - 1) * q
    lower = int(position)
    upper = min(lower + 1, len(ordered) - 1)
    fraction = position - lower
    return ordered[lower] * (1 - fraction) + ordered[upper] * fraction


def bootstrap_mean_ci(
    values: Sequence[float],
    *,
    confidence: float = 0.95,
    iterations: int = 2000,
    seed: int = 0,
) -> tuple[float, float]:
    if not values:
        raise ValueError("at least one value is required")
    if len(values) == 1:
        return values[0], values[0]
    rng = random.Random(seed)
    sample_size = len(values)
    estimates = [
        mean(values[rng.randrange(sample_size)] for _ in range(sample_size))
        for _ in range(iterations)
    ]
    alpha = 1.0 - confidence
    return _percentile(estimates, alpha / 2), _percentile(estimates, 1 - alpha / 2)


def estimate_action(
    action: ActionSpec,
    outcomes: Sequence[RolloutOutcome],
    *,
    bootstrap_seed: int = 0,
) -> ActionEstimate:
    if not outcomes:
        raise ValueError("at least one rollout outcome is required")
    values = [item.value for item in outcomes]
    low, high = bootstrap_mean_ci(values, seed=bootstrap_seed)
    return ActionEstimate(
        action_key=action_key(action),
        mean_value=mean(values),
        ci_low=low,
        ci_high=high,
        samples=len(outcomes),
        failures=sum(item.error is not None for item in outcomes),
    )


class ReferenceEvaluator:
    def __init__(
        self,
        backend: RolloutBackend,
        *,
        continuations: int = 20,
        bootstrap_seed: int = 0,
    ) -> None:
        if continuations < 2:
            raise ValueError("continuations must be at least 2")
        self.backend = backend
        self.continuations = continuations
        self.bootstrap_seed = bootstrap_seed

    def evaluate_case(self, case: GameCase) -> dict[str, ActionEstimate]:
        estimates: dict[str, ActionEstimate] = {}
        for action_index, action in enumerate(case.legal_actions):
            outcomes = [
                self.backend.evaluate(case, action, rollout_index=index)
                for index in range(self.continuations)
            ]
            estimate = estimate_action(
                action,
                outcomes,
                bootstrap_seed=self.bootstrap_seed + action_index,
            )
            estimates[estimate.action_key] = estimate
        return estimates


def confident_best(
    estimates: dict[str, ActionEstimate], *, minimum_gap: float = 0.0
) -> tuple[str | None, str]:
    """Return a reference action only when its CI clears the runner-up's CI."""

    if not estimates:
        return None, "no action estimates"
    ordered = sorted(estimates.values(), key=lambda item: item.mean_value, reverse=True)
    if len(ordered) == 1:
        return ordered[0].action_key, "only one legal action"
    best, second = ordered[:2]
    if best.ci_low <= second.ci_high + minimum_gap:
        return None, "best and runner-up confidence intervals overlap"
    return best.action_key, "confidence intervals separated"


def pair_is_primary_eligible(
    base: dict[str, ActionEstimate], causal: dict[str, ActionEstimate]
) -> tuple[bool, str]:
    base_best, base_reason = confident_best(base)
    causal_best, causal_reason = confident_best(causal)
    if base_best is None:
        return False, f"base ambiguous: {base_reason}"
    if causal_best is None:
        return False, f"causal ambiguous: {causal_reason}"
    if base_best == causal_best:
        return False, "intervention does not flip the rollout reference action"
    return True, "confident reference action flips"
