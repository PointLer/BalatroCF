"""Versioned action assessment helpers for the Stage A.5 collector.

The legacy ``legal_actions_for_state`` API is intentionally unchanged.  This
module exposes a richer, opt-in action surface so frozen historical runs do
not silently acquire new decisions before those actions are engine-tested.
"""

from __future__ import annotations

from dataclasses import dataclass
from enum import Enum
import math
from typing import Any, Iterable

from .canonical import state_hash
from .full_game import legal_actions_for_state
from .observations import agent_observation
from .schemas import ActionSpec, action_key


ACTION_SPACE_VERSION = "balatro-action-space-v2-stage-a5"
OBSERVATION_VERSION_STAGE_A5 = "balatro-observation-v3-stage-a5-no-seed-no-runtime-card-id"
RPC_SCHEMA_VERSION = "balatrobot-1.5.1-openrpc-1.3.2-plus-live-verified-pack"

# These are the player-action methods in the archived run82/run83 discovery
# payload. ``pack`` is deliberately absent: the same payload exposes no RPC
# method for selecting a card after opening a booster.
ARCHIVED_RPC_METHODS = frozenset(
    {
        "add", "buy", "cash_out", "discard", "gamestate", "health", "load",
        "menu", "next_round", "play", "play_ready", "rearrange", "reroll",
        "rpc.discover", "save", "screenshot", "select", "sell", "set", "skip",
        "start", "use",
    }
)

# The live rpc.discover/OpenRPC document for the inspected BalatroBot 1.5.1
# runtime omits `pack`, although balatrobot.lua loads endpoints/pack.lua and
# the endpoint is registered by the dispatcher. Stage A.5-Live directly
# executed both pack(skip=true) and pack(card=0) on restored engine states.
# Keep the omission visible, but allow the now source- and engine-verified
# method in this versioned Stage A.5 action surface.
LIVE_ENGINE_VERIFIED_METHOD_OVERRIDES = frozenset({"pack"})
STAGE_A5_RPC_METHODS = ARCHIVED_RPC_METHODS | LIVE_ENGINE_VERIFIED_METHOD_OVERRIDES


class ActionStatus(str, Enum):
    CANDIDATE = "CANDIDATE"
    RULE_VALIDATED = "RULE_VALIDATED"
    ENGINE_VERIFIED = "ENGINE_VERIFIED"
    REJECTED = "REJECTED"


class DecisionKind(str, Enum):
    DECISION = "DECISION"
    FORCED_TRANSITION = "FORCED_TRANSITION"
    TERMINAL = "TERMINAL"
    UNVERIFIED = "UNVERIFIED"


@dataclass(frozen=True, slots=True)
class ActionAssessment:
    action: ActionSpec
    category: str
    status: ActionStatus
    reason: str

    @property
    def agent_selectable(self) -> bool:
        return self.status in {ActionStatus.RULE_VALIDATED, ActionStatus.ENGINE_VERIFIED}


def stage_a5_observation(state: dict[str, Any]) -> dict[str, Any]:
    """Create a visible observation without seed, hidden deck, or runtime IDs."""
    view = agent_observation(state, hide_full_deck=True)
    for key in ("seed", "rng", "rng_state", "rng_digest", "random_state", "deck_order", "future_draw_order"):
        view.pop(key, None)

    def strip_runtime_ids(value: Any) -> Any:
        if isinstance(value, dict):
            return {key: strip_runtime_ids(child) for key, child in value.items() if str(key).casefold() != "id"}
        if isinstance(value, list):
            return [strip_runtime_ids(child) for child in value]
        return value

    return strip_runtime_ids(view)


def semantic_state_hash(state: dict[str, Any]) -> str:
    return state_hash(stage_a5_observation(state))


def action_category(action: ActionSpec) -> str:
    if action.action == "buy":
        for key in ("card", "pack", "voucher"):
            if key in action.arguments:
                return f"buy.{key}"
        return "buy.unknown"
    if action.action == "sell":
        for key in ("joker", "consumable"):
            if key in action.arguments:
                return f"sell.{key}"
        return "sell.unknown"
    if action.action == "use":
        return "use.consumable"
    return action.action


def semantic_action_key(state: dict[str, Any], action: ActionSpec) -> str:
    """Resolve indexed targets to stable visible identities where possible."""
    args = action.arguments
    area_for_index = {
        "card": "shop", "pack": "packs", "voucher": "vouchers",
        "joker": "jokers", "consumable": "consumables",
    }
    for index_key, area_name in area_for_index.items():
        if index_key not in args:
            continue
        index = args.get(index_key)
        area = state.get(area_name, {})
        cards = area.get("cards", []) if isinstance(area, dict) else []
        if isinstance(index, int) and not isinstance(index, bool) and isinstance(cards, list) and 0 <= index < len(cards):
            target = cards[index]
            if isinstance(target, dict):
                identity = {
                    key: target.get(key)
                    for key in ("key", "set", "edition", "enhancement", "seal", "eternal")
                    if key in target
                }
                return f"{action.action}:{index_key}:{index}:{identity}"
    if action.action in {"play", "discard"}:
        hand = state.get("hand", {})
        cards = hand.get("cards", []) if isinstance(hand, dict) else []
        targets = []
        for index in args.get("cards", []) if isinstance(args.get("cards"), list) else []:
            card = cards[index] if isinstance(index, int) and not isinstance(index, bool) and isinstance(cards, list) and 0 <= index < len(cards) else {}
            targets.append((index, card.get("key") if isinstance(card, dict) else None))
        return f"{action.action}:{targets}"
    return action_key(action)


def _area_cards(state: dict[str, Any], area_name: str) -> list[Any] | None:
    area = state.get(area_name)
    if not isinstance(area, dict) or not isinstance(area.get("cards"), list):
        return None
    # Preserve physical list positions: RPC indices address this exact array.
    return area["cards"]


def _price(card: dict[str, Any]) -> float | None:
    costs = card.get("cost")
    if isinstance(costs, dict):
        value = costs.get("buy")
    else:
        value = card.get("price")
    if isinstance(value, bool) or not isinstance(value, (int, float)) or not math.isfinite(float(value)):
        return None
    return float(value)


def _money(state: dict[str, Any]) -> float | None:
    value = state.get("money")
    if isinstance(value, bool) or not isinstance(value, (int, float)) or not math.isfinite(float(value)):
        return None
    return float(value)


def _known_capacity(area: Any) -> tuple[int, int] | None:
    if not isinstance(area, dict):
        return None
    count, limit = area.get("count"), area.get("limit")
    if any(isinstance(value, bool) or not isinstance(value, int) or value < 0 for value in (count, limit)):
        return None
    return count, limit


def _edition_is_negative(card: dict[str, Any]) -> bool:
    edition = card.get("edition")
    if isinstance(edition, str) and edition.casefold() == "negative":
        return True
    if isinstance(edition, dict) and any(str(key).casefold() == "negative" and bool(value) for key, value in edition.items()):
        return True
    modifier = card.get("modifier")
    if isinstance(modifier, dict):
        return _edition_is_negative(modifier)
    if isinstance(modifier, list):
        return any(isinstance(item, str) and item.casefold() == "negative" for item in modifier)
    return False


def _index_arg(action: ActionSpec, name: str, allowed_keys: set[str]) -> tuple[int | None, str | None]:
    if set(action.arguments) != allowed_keys:
        return None, f"expected exactly arguments {sorted(allowed_keys)}"
    value = action.arguments.get(name)
    if isinstance(value, bool) or not isinstance(value, int) or value < 0:
        return None, f"{name} must be a non-negative integer index"
    return value, None


def assess_action(
    state: dict[str, Any],
    action: ActionSpec,
    *,
    rpc_methods: Iterable[str] = STAGE_A5_RPC_METHODS,
    engine_verified_pairs: set[tuple[str, str]] | frozenset[tuple[str, str]] = frozenset(),
) -> ActionAssessment:
    """Assess one proposed action without treating an RPC method as proof of legality."""
    category = action_category(action)
    methods = set(rpc_methods)

    def result(status: ActionStatus, reason: str) -> ActionAssessment:
        # Engine evidence is bound to the canonical full state, not the
        # seed-hidden Agent-view hash; otherwise two public-equivalent states
        # with different hidden RNG/deck state could share certification.
        if status != ActionStatus.REJECTED and (state_hash(state), action_key(action)) in engine_verified_pairs:
            return ActionAssessment(action, category, ActionStatus.ENGINE_VERIFIED, "exact state/action pair appears in engine evidence; " + reason)
        return ActionAssessment(action, category, status, reason)

    if action.action not in methods:
        return result(ActionStatus.REJECTED, f"RPC method {action.action!r} is absent from pinned discovery schema")

    phase = str(state.get("state", ""))
    if action.action == "buy":
        keys = set(action.arguments)
        selectors = keys & {"card", "pack", "voucher"}
        if len(selectors) != 1 or keys != selectors:
            return result(ActionStatus.REJECTED, "buy requires exactly one of card, pack, or voucher")
        selector = next(iter(selectors))
        index, error = _index_arg(action, selector, {selector})
        if error:
            return result(ActionStatus.REJECTED, error)
        if phase != "SHOP":
            return result(ActionStatus.REJECTED, "buy is only generated for SHOP")
        area_name = {"card": "shop", "pack": "packs", "voucher": "vouchers"}[selector]
        cards = _area_cards(state, area_name)
        if cards is None:
            return result(ActionStatus.CANDIDATE, f"{area_name} inventory is absent or malformed")
        if index is None or index >= len(cards):
            return result(ActionStatus.REJECTED, f"{selector} index is outside the {area_name} inventory")
        item = cards[index]
        if not isinstance(item, dict):
            return result(ActionStatus.CANDIDATE, f"{area_name}[{index}] is not a card object")
        price = _price(item)
        money = _money(state)
        if price is None or money is None:
            return result(ActionStatus.CANDIDATE, "price or current money is unknown")
        if price > money:
            return result(ActionStatus.REJECTED, f"price {price:g} exceeds money {money:g}")
        item_set = str(item.get("set", item.get("kind", ""))).upper()
        if selector == "card" and item_set == "JOKER":
            area = state.get("jokers")
            capacity = _known_capacity(area)
            if capacity is None:
                return result(ActionStatus.CANDIDATE, "Joker slot occupancy is unknown")
            if capacity[0] >= capacity[1]:
                if _edition_is_negative(item):
                    return result(ActionStatus.CANDIDATE, "full slots with Negative-edition exception not engine-verified")
                return result(ActionStatus.REJECTED, "Joker slots are full")
        if selector == "card" and item_set in {"TAROT", "PLANET", "SPECTRAL", "CONSUMABLE"}:
            area = state.get("consumables")
            capacity = _known_capacity(area)
            if capacity is None:
                return result(ActionStatus.CANDIDATE, "consumable slot occupancy is unknown")
            if capacity[0] >= capacity[1]:
                if _edition_is_negative(item):
                    return result(ActionStatus.CANDIDATE, "full consumable slots with Negative-edition exception not engine-verified")
                return result(ActionStatus.REJECTED, "consumable slots are full")
        return result(ActionStatus.RULE_VALIDATED, f"pinned buy schema, index, phase, price, and known capacity checks pass for {selector}={index}")

    if action.action == "next_round":
        return result(ActionStatus.RULE_VALIDATED if phase == "SHOP" and not action.arguments else ActionStatus.REJECTED, "valid SHOP transition" if phase == "SHOP" and not action.arguments else "next_round requires SHOP and no arguments")

    if action.action == "reroll":
        if phase != "SHOP" or action.arguments:
            return result(ActionStatus.REJECTED, "reroll requires SHOP and no arguments")
        round_state = state.get("round", {})
        cost = round_state.get("reroll_cost") if isinstance(round_state, dict) else None
        money = _money(state)
        if not isinstance(cost, (int, float)) or isinstance(cost, bool) or not math.isfinite(float(cost)) or money is None:
            return result(ActionStatus.CANDIDATE, "reroll cost or money is unknown")
        if float(cost) > money:
            return result(ActionStatus.REJECTED, f"reroll cost {cost} exceeds money {money:g}")
        return result(ActionStatus.RULE_VALIDATED, "SHOP, no-argument schema, and sufficient reroll funds")

    if action.action == "sell":
        selectors = set(action.arguments) & {"joker", "consumable"}
        if len(selectors) != 1 or set(action.arguments) != selectors:
            return result(ActionStatus.REJECTED, "sell requires exactly one of joker or consumable")
        selector = next(iter(selectors))
        index, error = _index_arg(action, selector, {selector})
        if error:
            return result(ActionStatus.REJECTED, error)
        if phase != "SHOP":
            return result(ActionStatus.REJECTED, "sell is only generated for SHOP")
        area_name = "jokers" if selector == "joker" else "consumables"
        cards = _area_cards(state, area_name)
        if cards is None:
            return result(ActionStatus.CANDIDATE, f"{area_name} inventory is absent or malformed")
        if index is None or index >= len(cards):
            return result(ActionStatus.REJECTED, f"{selector} index is outside the {area_name} inventory")
        card = cards[index]
        if not isinstance(card, dict):
            return result(ActionStatus.CANDIDATE, f"{area_name}[{index}] is not a card object")
        if selector == "joker":
            eternal = card.get("eternal")
            if eternal is True:
                return result(ActionStatus.REJECTED, "Eternal Joker cannot be sold")
            if eternal is not False:
                return result(ActionStatus.CANDIDATE, "Eternal status is not explicit in the saved observation")
        return result(ActionStatus.CANDIDATE, "RPC supports this sell target, but state-specific sellability/value is not fully represented")

    if action.action == "use":
        allowed = {"consumable", "cards"}
        if not set(action.arguments) <= allowed or "consumable" not in action.arguments:
            return result(ActionStatus.REJECTED, "use requires consumable index and optional cards indices")
        index = action.arguments.get("consumable")
        if isinstance(index, bool) or not isinstance(index, int) or index < 0:
            return result(ActionStatus.REJECTED, "consumable must be a non-negative integer index")
        if phase not in {"SHOP", "SELECTING_HAND"}:
            return result(ActionStatus.CANDIDATE, f"use in phase {phase!r} is not statically covered")
        cards = _area_cards(state, "consumables")
        if cards is None:
            return result(ActionStatus.CANDIDATE, "consumable inventory is absent or malformed")
        if index >= len(cards):
            return result(ActionStatus.REJECTED, "consumable index is outside the inventory")
        targets = action.arguments.get("cards")
        hand = state.get("hand", {}).get("cards", []) if isinstance(state.get("hand"), dict) else []
        if targets is not None:
            if not isinstance(targets, list) or any(isinstance(i, bool) or not isinstance(i, int) or i < 0 or i >= len(hand) for i in targets) or len(set(targets)) != len(targets):
                return result(ActionStatus.REJECTED, "cards targets must be distinct in-range hand indices")
        return result(ActionStatus.CANDIDATE, "consumable-specific usability and target requirements are not inferable from the current observation")

    if action.action in {"play", "discard"}:
        if phase != "SELECTING_HAND":
            return result(ActionStatus.REJECTED, f"{action.action} requires SELECTING_HAND")
        if set(action.arguments) != {"cards"}:
            return result(ActionStatus.REJECTED, f"{action.action} requires exactly a cards array")
        indexes = action.arguments.get("cards")
        hand = state.get("hand", {})
        hand_cards = hand.get("cards", []) if isinstance(hand, dict) else []
        if not isinstance(indexes, list) or not indexes:
            return result(ActionStatus.REJECTED, "cards must be a non-empty index list")
        if any(isinstance(i, bool) or not isinstance(i, int) for i in indexes):
            return result(ActionStatus.REJECTED, "card indices must be integers")
        if len(set(indexes)) != len(indexes):
            return result(ActionStatus.REJECTED, "duplicate card indices are not allowed")
        if any(i < 0 or i >= len(hand_cards) for i in indexes):
            return result(ActionStatus.REJECTED, "card index is outside the current hand")
        highlighted_limit = hand.get("highlighted_limit") if isinstance(hand, dict) else None
        limit = min(5, highlighted_limit) if isinstance(highlighted_limit, int) and not isinstance(highlighted_limit, bool) and highlighted_limit > 0 else 5
        if len(indexes) > limit:
            return result(ActionStatus.REJECTED, f"selected card count exceeds limit {limit}")
        round_state = state.get("round", {})
        available = round_state.get("hands_left" if action.action == "play" else "discards_left") if isinstance(round_state, dict) else None
        if isinstance(available, int) and not isinstance(available, bool) and available <= 0:
            return result(ActionStatus.REJECTED, f"no {action.action} resource remains")
        if isinstance(available, bool) or available is None or not isinstance(available, int):
            return result(ActionStatus.CANDIDATE, f"remaining {action.action} resource is unknown")
        return result(ActionStatus.RULE_VALIDATED, f"phase, distinct hand indices, selection limit, and {action.action} resource checks pass")

    if action.action == "select":
        return result(ActionStatus.RULE_VALIDATED if phase == "BLIND_SELECT" and not action.arguments else ActionStatus.REJECTED, "valid blind select" if phase == "BLIND_SELECT" and not action.arguments else "select requires BLIND_SELECT and no arguments")

    if action.action == "skip":
        if phase != "BLIND_SELECT" or action.arguments:
            return result(ActionStatus.REJECTED, "skip requires BLIND_SELECT and no arguments")
        current = state.get("blinds", {}).get("current", {}) if isinstance(state.get("blinds"), dict) else {}
        key = str(current.get("key", "")).casefold() if isinstance(current, dict) else ""
        if key in {"small", "big", "blind_small", "blind_big"}:
            return result(ActionStatus.RULE_VALIDATED, "skip is restricted to small/big blind by the pinned rule")
        if key in {"boss", "blind_boss"}:
            return result(ActionStatus.REJECTED, "boss blind cannot be skipped")
        return result(ActionStatus.CANDIDATE, "current blind identity is not explicit")

    if action.action == "cash_out":
        return result(ActionStatus.RULE_VALIDATED if phase == "ROUND_EVAL" and not action.arguments else ActionStatus.REJECTED, "valid ROUND_EVAL transition" if phase == "ROUND_EVAL" and not action.arguments else "cash_out requires ROUND_EVAL and no arguments")

    if action.action == "pack":
        keys = set(action.arguments)
        phase = str(state.get("state", ""))
        if phase != "SMODS_BOOSTER_OPENED":
            return result(ActionStatus.REJECTED, "pack interaction requires SMODS_BOOSTER_OPENED")
        if keys == {"skip"}:
            return result(
                ActionStatus.RULE_VALIDATED
                if action.arguments.get("skip") is True
                else ActionStatus.REJECTED,
                "live endpoint accepts pack(skip=true) only" if action.arguments.get("skip") is True else "skip must be true",
            )
        if not keys <= {"card", "targets"} or "card" not in keys:
            return result(ActionStatus.REJECTED, "pack requires card index and optional targets, or skip=true")
        index, error = _index_arg(action, "card", keys)
        if error:
            return result(ActionStatus.REJECTED, error)
        pack_cards = _area_cards(state, "pack")
        if pack_cards is None:
            return result(ActionStatus.CANDIDATE, "opened pack inventory is absent or malformed")
        if index is None or index >= len(pack_cards):
            return result(ActionStatus.REJECTED, "card index is outside the opened pack")
        item = pack_cards[index]
        if not isinstance(item, dict):
            return result(ActionStatus.CANDIDATE, "opened pack card is not a card object")
        if "targets" in action.arguments:
            targets = action.arguments["targets"]
            hand = _area_cards(state, "hand") or []
            if not isinstance(targets, list) or any(
                isinstance(i, bool) or not isinstance(i, int) or i < 0 or i >= len(hand)
                for i in targets
            ) or len(set(targets)) != len(targets):
                return result(ActionStatus.REJECTED, "targets must be distinct in-range hand indices")
        item_set = str(item.get("set", "")).upper()
        if item_set == "JOKER":
            capacity = _known_capacity(state.get("jokers"))
            if capacity is None:
                return result(ActionStatus.CANDIDATE, "Joker slot capacity is unknown")
            if capacity[0] >= capacity[1]:
                return result(ActionStatus.REJECTED, "opened Joker cannot be selected because Joker slots are full")
        if item_set in {"TAROT", "SPECTRAL"}:
            # The game-specific target requirement is not fully present in the
            # current observation schema. A valid index list alone does not
            # establish that this particular card accepts that target count.
            return result(ActionStatus.CANDIDATE, "target indices are in range, but card-specific target requirements are not established")
        return result(ActionStatus.RULE_VALIDATED, "opened-pack phase, RPC source/schema, target index, and visible capacity checks pass")

    return result(ActionStatus.CANDIDATE, "RPC method exists but action semantics are not implemented in Stage A.5")


def enumerate_action_assessments(
    state: dict[str, Any],
    *,
    rpc_methods: Iterable[str] = STAGE_A5_RPC_METHODS,
    engine_verified_pairs: set[tuple[str, str]] | frozenset[tuple[str, str]] = frozenset(),
) -> list[ActionAssessment]:
    """Enumerate legacy actions plus schema-backed shop candidates for audit."""
    proposed = list(legal_actions_for_state(state))
    if str(state.get("state", "")) == "SHOP":
        for selector, area_name in (("pack", "packs"), ("voucher", "vouchers")):
            cards = _area_cards(state, area_name) or []
            proposed.extend(ActionSpec("buy", {selector: index}) for index in range(len(cards)))
        round_state = state.get("round", {})
        if isinstance(round_state, dict) and "reroll_cost" in round_state:
            proposed.append(ActionSpec("reroll"))
        for selector, area_name in (("joker", "jokers"), ("consumable", "consumables")):
            cards = _area_cards(state, area_name) or []
            proposed.extend(ActionSpec("sell", {selector: index}) for index in range(len(cards)))
        consumables = _area_cards(state, "consumables") or []
        proposed.extend(ActionSpec("use", {"consumable": index}) for index in range(len(consumables)))
    elif str(state.get("state", "")) == "SMODS_BOOSTER_OPENED" and "pack" in set(rpc_methods):
        proposed.append(ActionSpec("pack", {"skip": True}))
        pack_cards = _area_cards(state, "pack") or []
        proposed.extend(ActionSpec("pack", {"card": index}) for index in range(len(pack_cards)))

    seen: set[str] = set()
    result: list[ActionAssessment] = []
    for action in proposed:
        key = action_key(action)
        if key in seen:
            continue
        seen.add(key)
        result.append(
            assess_action(
                state,
                action,
                rpc_methods=rpc_methods,
                engine_verified_pairs=engine_verified_pairs,
            )
        )
    return result


def stage_a5_actions_for_agent(assessments: Iterable[ActionAssessment]) -> list[ActionSpec]:
    """Only return actions that pass static rules or exact-state engine evidence."""
    return [item.action for item in assessments if item.agent_selectable]


def stage_a5_legal_actions_for_state(
    state: dict[str, Any],
    *,
    rpc_methods: Iterable[str] = STAGE_A5_RPC_METHODS,
    engine_verified_pairs: set[tuple[str, str]] | frozenset[tuple[str, str]] = frozenset(),
) -> list[ActionSpec]:
    """Opt-in action provider for Stage A.5; the historical runner stays unchanged."""
    return stage_a5_actions_for_agent(
        enumerate_action_assessments(
            state,
            rpc_methods=rpc_methods,
            engine_verified_pairs=engine_verified_pairs,
        )
    )


def classify_decision(assessments: Iterable[ActionAssessment], *, terminal: bool = False) -> DecisionKind:
    if terminal:
        return DecisionKind.TERMINAL
    assessments = list(assessments)
    validated = [item for item in assessments if item.agent_selectable]
    signatures = {item.category + "|" + action_key(item.action) for item in validated}
    if len(signatures) >= 2:
        return DecisionKind.DECISION
    if any(item.status == ActionStatus.CANDIDATE for item in assessments):
        return DecisionKind.UNVERIFIED
    if len(signatures) == 1:
        return DecisionKind.FORCED_TRANSITION
    return DecisionKind.UNVERIFIED
