from __future__ import annotations

from copy import deepcopy
from typing import Any


OBSERVATION_SCHEMA_VERSION = "balatro-observation-v2-no-runtime-card-id"

# BalatroBot serializes each card's runtime `sort_id` as `id`. RPC actions use
# the card area's 0-based array position, so the field is not an action key.
CARD_AREA_NAMES = ("cards", "hand", "jokers", "consumables", "shop", "vouchers", "packs", "pack")


def agent_observation(
    state: dict[str, Any], *, hide_full_deck: bool = False
) -> dict[str, Any]:
    """Return a detached Agent view without volatile per-run card IDs.

    Card identity/effect fields and list order are preserved. The input state,
    legal actions, action arguments, and non-card `id` fields are untouched.
    Full-deck hiding remains opt-in to preserve existing task visibility rules.
    """
    observation = deepcopy(state)
    if hide_full_deck:
        observation.pop("cards", None)

    for area_name in CARD_AREA_NAMES:
        area = observation.get(area_name)
        if not isinstance(area, dict):
            continue
        cards = area.get("cards")
        if not isinstance(cards, list):
            continue
        for card in cards:
            if isinstance(card, dict):
                card.pop("id", None)
    return observation
