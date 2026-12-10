from __future__ import annotations

import json
from itertools import combinations
import time
import uuid
from dataclasses import asdict, dataclass, field
from datetime import datetime, timezone
from typing import Any, Callable, Sequence

from .agents import DecisionAgent
from .canonical import state_hash
from .observations import OBSERVATION_SCHEMA_VERSION, agent_observation
from .rpc import BalatroBotClient, BalatroBotError
from .schemas import ActionSpec, GameCase, action_key


@dataclass(slots=True)
class FullGameResult:
    run_id: str
    agent_id: str
    source: str
    model_config: dict[str, Any]
    seed: str
    deck: str
    stake: str
    outcome: str
    terminal_reason: str
    environment_steps: int
    calls: int
    tokens: int
    latency_seconds: float
    errors: list[dict[str, Any]]
    trace: list[dict[str, Any]]
    defeated_blinds: list[dict[str, Any]] = field(default_factory=list)
    protocol_version: str = "BCF-PROTOCOL-001"

    def to_dict(self) -> dict[str, Any]:
        return asdict(self)


def legal_actions_for_state(state: dict[str, Any]) -> list[ActionSpec]:
    """Small, explicit action surface shared by every full-game system.

    It follows the documented BalatroBot states. The runner records an
    unsupported state instead of silently inventing an action.
    """
    phase = str(state.get("state", ""))
    if phase == "BLIND_SELECT":
        actions = [ActionSpec("select")]
        blind = state.get("blinds", {}).get("current", {})
        if isinstance(blind, dict) and str(blind.get("key", "")).casefold() in {
            "small",
            "big",
            "blind_small",
            "blind_big",
        }:
            actions.append(ActionSpec("skip"))
        return actions
    if phase == "SELECTING_HAND":
        hand = state.get("hand", {})
        cards = hand.get("cards", []) if isinstance(hand, dict) else []
        n = len(cards) if isinstance(cards, list) else 0
        if n == 0:
            return []
        highlighted_limit = int(hand.get("highlighted_limit", 5) or 5) if isinstance(hand, dict) else 5
        action_limit = min(5, highlighted_limit, n)
        play_actions = [
            ActionSpec("play", {"cards": list(indexes)})
            for size in range(1, action_limit + 1)
            for indexes in combinations(range(n), size)
        ]
        # Preserve the legacy default action at index 0 for deterministic
        # baselines that select the first legal action outside the shop.
        preferred_play = ActionSpec("play", {"cards": list(range(action_limit))})
        actions = [preferred_play]
        discards = state.get("round", {}).get("discards_left", 0)
        if int(discards or 0) > 0:
            discard_actions = [
                ActionSpec("discard", {"cards": list(indexes)})
                for size in range(1, action_limit + 1)
                for indexes in combinations(range(n), size)
            ]
            preferred_discard = ActionSpec("discard", {"cards": [0]})
            actions.append(preferred_discard)
            actions.extend(
                action
                for action in play_actions
                if action_key(action) != action_key(preferred_play)
            )
            actions.extend(
                action
                for action in discard_actions
                if action_key(action) != action_key(preferred_discard)
            )
            return actions
        actions.extend(
            action
            for action in play_actions
            if action_key(action) != action_key(preferred_play)
        )
        return actions
    if phase == "ROUND_EVAL":
        return [ActionSpec("cash_out")]
    if phase == "SHOP":
        actions = [ActionSpec("next_round")]
        shop = state.get("shop", {})
        cards = shop.get("cards", []) if isinstance(shop, dict) else []
        money = float(state.get("money", 0) or 0)
        jokers = state.get("jokers", {})
        joker_count = int(jokers.get("count", 0) or 0) if isinstance(jokers, dict) else 0
        joker_limit = int(jokers.get("limit", 0) or 0) if isinstance(jokers, dict) else 0
        consumables = state.get("consumables", {})
        consumable_count = (
            int(consumables.get("count", 0) or 0)
            if isinstance(consumables, dict)
            else 0
        )
        consumable_limit = (
            int(consumables.get("limit", 0) or 0)
            if isinstance(consumables, dict)
            else 0
        )
        consumable_slots_known = (
            isinstance(consumables, dict)
            and "count" in consumables
            and "limit" in consumables
        )
        consumable_sets = {"TAROT", "PLANET", "SPECTRAL", "CONSUMABLE"}
        if isinstance(cards, list):
            for index, card in enumerate(cards):
                if not isinstance(card, dict):
                    continue
                cost = card.get("cost", {})
                price = float(cost.get("buy", card.get("price", money + 1)) or 0)
                kind = str(card.get("set", card.get("kind", ""))).upper()
                if price <= money and (kind != "JOKER" or joker_count < joker_limit):
                    if (
                        kind in consumable_sets
                        and consumable_slots_known
                        and consumable_count >= consumable_limit
                    ):
                        continue
                    actions.append(ActionSpec("buy", {"card": index}))
        return actions
    if phase == "SMODS_BOOSTER_OPENED":
        pack = state.get("pack", {})
        cards = pack.get("cards", []) if isinstance(pack, dict) else []
        actions = [ActionSpec("pack", {"skip": True})]
        if isinstance(cards, list) and cards:
            actions.append(ActionSpec("pack", {"card": 0}))
        return actions
    return []


def _execute(client: BalatroBotClient, action: ActionSpec) -> dict[str, Any]:
    return client.execute(action.action, action.arguments)


def _visible_observation(state: dict[str, Any]) -> dict[str, Any]:
    """Hide the full deck and volatile runtime card IDs from the Agent view."""
    return agent_observation(state, hide_full_deck=True)


def run_full_game(
    client: BalatroBotClient,
    agent: DecisionAgent,
    *,
    seed: str,
    deck: str = "RED",
    stake: str = "WHITE",
    max_steps: int = 400,
    action_provider: Callable[[dict[str, Any]], list[ActionSpec]] | None = None,
    observation_builder: Callable[[dict[str, Any]], dict[str, Any]] | None = None,
    decision_recorder: Any | None = None,
    max_empty_state_refreshes: int = 3,
) -> FullGameResult:
    run_id = f"full:{agent.agent_id}:{seed}:{uuid.uuid4().hex[:8]}"
    trace: list[dict[str, Any]] = []
    defeated_blinds: list[dict[str, Any]] = []
    errors: list[dict[str, Any]] = []
    calls = tokens = steps = 0
    total_latency = 0.0
    start_time = datetime.now(timezone.utc).isoformat()
    model_config: dict[str, Any] = {
        "agent_id": agent.agent_id,
        "source": agent.source,
        "prompt_version": "balatro-cf-system-v1",
        "action_schema_version": "balatro-cf-action-v1",
        "observation_schema_version": OBSERVATION_SCHEMA_VERSION,
        "start_time": start_time,
    }
    try:
        client.execute("menu")
        state = client.execute("start", {"deck": deck, "stake": stake, "seed": seed})
    except Exception as exc:
        errors.append({"stage": "start", "error": f"{type(exc).__name__}: {exc}"})
        return FullGameResult(run_id, agent.agent_id, agent.source, model_config, seed, deck, stake, "error", "start_error", 0, calls, tokens, total_latency, errors, trace, defeated_blinds)

    outcome = "unknown"
    terminal_reason = "max_steps"
    empty_state_refreshes = 0
    while steps < max_steps:
        phase = str(state.get("state", ""))
        if phase == "GAME_OVER":
            if decision_recorder is not None:
                terminal_handle = decision_recorder.begin(
                    client=None,
                    raw_state=state,
                    proposed_actions=[],
                    root_id=run_id,
                    seed=seed,
                    policy_id=agent.agent_id,
                    step=steps,
                    terminal=True,
                )
                decision_recorder.finish(
                    terminal_handle,
                    selected_action=None,
                    successor_state=state,
                    rpc_seconds=None,
                    decision_seconds=None,
                )
            outcome = "win" if bool(state.get("won")) else "loss"
            terminal_reason = "game_over"
            break
        if phase == "MENU":
            terminal_reason = "unexpected_menu"
            outcome = "error"
            break
        actions = (action_provider or legal_actions_for_state)(state)
        if not actions:
            recorder_handle = None
            if decision_recorder is not None:
                recorder_handle = decision_recorder.begin(
                    client=None,
                    raw_state=state,
                    proposed_actions=[],
                    root_id=run_id,
                    seed=seed,
                    policy_id=agent.agent_id,
                    step=steps,
                )
                decision_recorder.finish(
                    recorder_handle,
                    selected_action=None,
                    successor_state=None,
                    rpc_seconds=None,
                    decision_seconds=None,
                    error="no verified actions for observed phase",
                )
            if empty_state_refreshes >= max_empty_state_refreshes:
                errors.append({"stage": "action_enumeration", "state": phase, "error": "empty action list persisted after bounded gamestate refreshes"})
                outcome = "error"
                terminal_reason = "unsupported_state_no_verified_actions"
                break
            try:
                state = client.gamestate()
                calls += 1
                empty_state_refreshes += 1
                continue
            except Exception as exc:
                errors.append({"stage": "gamestate", "state": phase, "error": f"{type(exc).__name__}: {exc}"})
                outcome = "error"
                terminal_reason = "gamestate_error"
                break
        empty_state_refreshes = 0
        wall_started = time.perf_counter()
        visible_state = (observation_builder or _visible_observation)(state)
        case = GameCase(
            case_id=f"{run_id}:step{steps}", pair_id=run_id, variant="base",
            checkpoint_hash=state_hash(state), seed=seed, ante=int(state.get("ante_num", 0) or 0),
            round=int(state.get("round_num", 0) or 0), state_before=visible_state,
            legal_actions=actions, intervention_type="none", intervention_delta={},
            reference_action_values={action_key(a): 0.5 for a in actions}, expected_direction="baseline",
            tags=["full_game", phase], split="exploratory",
        )
        recorder_handle = None
        if decision_recorder is not None:
            recorder_handle = decision_recorder.begin(
                client=client,
                raw_state=state,
                proposed_actions=actions,
                root_id=run_id,
                seed=seed,
                policy_id=agent.agent_id,
                step=steps,
            )
        t0 = time.perf_counter()
        decision = agent.choose_action(case, repeat_index=0)
        if decision.metadata:
            model_config.update(decision.metadata)
        latency = time.perf_counter() - t0
        total_latency += latency
        tokens += decision.tokens
        chosen = decision.action
        row = {
            "step": steps, "state": phase, "state_hash": case.checkpoint_hash,
            "ante_num": state.get("ante_num"), "round_num": state.get("round_num"),
            "current_blind": state.get("blinds", {}).get("current") if isinstance(state.get("blinds"), dict) else None,
            "legal_actions": [a.to_dict() for a in actions],
            "chosen_action": chosen.to_dict() if chosen else None,
            "error": decision.error, "tokens": decision.tokens,
            "latency_seconds": latency,
        }
        if decision.error or chosen is None or action_key(chosen) not in {action_key(a) for a in actions}:
            error = decision.error or "illegal_or_missing_action"
            row["error"] = error
            errors.append({"stage": "decision", "step": steps, "state": phase, "error": error})
            trace.append(row)
            if decision_recorder is not None and recorder_handle is not None:
                decision_recorder.finish(
                    recorder_handle,
                    selected_action=chosen,
                    successor_state=None,
                    rpc_seconds=None,
                    decision_seconds=latency,
                    error=error,
                )
            outcome = "error"
            terminal_reason = "illegal_or_parse_failure"
            break
        t1 = time.perf_counter()
        try:
            state = _execute(client, chosen)
            calls += 1
            row["successor_hash"] = state_hash(state)
            if phase == "ROUND_EVAL" and chosen.action == "cash_out":
                defeated_blinds.append({
                    "event": "defeated_blind",
                    "step": steps,
                    "ante_num": row.get("ante_num"),
                    "round_num": row.get("round_num"),
                    "state_hash_before": case.checkpoint_hash,
                    "state_hash_after": row["successor_hash"],
                })
        except (BalatroBotError, ConnectionError, TimeoutError, Exception) as exc:
            calls += 1
            row["rpc_error"] = f"{type(exc).__name__}: {exc}"
            errors.append({"stage": "execute", "step": steps, "state": phase, "error": row["rpc_error"]})
            trace.append(row)
            if decision_recorder is not None and recorder_handle is not None:
                decision_recorder.finish(
                    recorder_handle,
                    selected_action=chosen,
                    successor_state=None,
                    rpc_seconds=time.perf_counter() - t1,
                    decision_seconds=latency,
                    error=row["rpc_error"],
                )
            outcome = "error"
            terminal_reason = "rpc_error"
            break
        row["rpc_latency_seconds"] = time.perf_counter() - t1
        trace.append(row)
        if decision_recorder is not None and recorder_handle is not None:
            decision_recorder.finish(
                recorder_handle,
                selected_action=chosen,
                successor_state=state,
                rpc_seconds=row["rpc_latency_seconds"],
                decision_seconds=latency,
                error=None,
            )
        steps += 1
    else:
        outcome = "error"
        terminal_reason = "max_steps"
    return FullGameResult(run_id, agent.agent_id, agent.source, model_config, seed, deck, stake, outcome, terminal_reason, steps, calls, tokens, total_latency, errors, trace, defeated_blinds)
