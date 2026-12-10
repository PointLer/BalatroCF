from balatro_cf.agents import PublicHandGreedyAgent
from balatro_cf.full_game import legal_actions_for_state
from balatro_cf.schemas import GameCase, action_key


def _shop_state(consumable_count: int, consumable_limit: int) -> dict:
    return {
        "state": "SHOP",
        "money": 20,
        "jokers": {"count": 0, "limit": 5},
        "consumables": {"count": consumable_count, "limit": consumable_limit},
        "shop": {
            "cards": [
                {"set": "PLANET", "cost": {"buy": 3}},
                {"set": "JOKER", "cost": {"buy": 5}},
            ]
        },
    }


def test_full_consumable_slots_exclude_consumable_purchase_but_keep_joker():
    actions = legal_actions_for_state(_shop_state(consumable_count=2, consumable_limit=2))
    assert [(a.action, a.arguments) for a in actions] == [
        ("next_round", {}),
        ("buy", {"card": 1}),
    ]


def test_open_consumable_slot_allows_consumable_purchase():
    actions = legal_actions_for_state(_shop_state(consumable_count=1, consumable_limit=2))
    assert [(a.action, a.arguments) for a in actions] == [
        ("next_round", {}),
        ("buy", {"card": 0}),
        ("buy", {"card": 1}),
    ]


def test_unknown_consumable_capacity_is_not_assumed_full():
    state = _shop_state(consumable_count=0, consumable_limit=2)
    del state["consumables"]
    state["shop"]["cards"] = [{"set": "TAROT", "cost": {"buy": 3}}]
    actions = legal_actions_for_state(state)
    assert [(a.action, a.arguments) for a in actions] == [
        ("next_round", {}),
        ("buy", {"card": 0}),
    ]


def _hand_state(card_count: int = 8) -> dict:
    ranks = ["2", "3", "4", "5", "6", "7", "8", "9"]
    suits = ["H", "S", "D", "C"]
    return {
        "state": "SELECTING_HAND",
        "hand": {
            "highlighted_limit": 5,
            "cards": [
                {"key": f"{suits[index % len(suits)]}_{ranks[index]}", "value": {"rank": ranks[index], "suit": suits[index % len(suits)]}, "state": {}, "modifier": {}}
                for index in range(card_count)
            ],
        },
        "hands": {},
        "jokers": {"count": 0, "limit": 5, "cards": []},
        "round": {"discards_left": 2, "hands_left": 3, "chips": 0},
        "blinds": {"current": {"status": "CURRENT", "score": 100000, "name": "Test Blind"}},
    }


def _case(state: dict) -> GameCase:
    return GameCase(
        case_id="g2-unit-test",
        pair_id="g2-unit-test",
        variant="base",
        checkpoint_hash="unit-test-hash",
        seed="unit-test-seed",
        ante=1,
        round=1,
        state_before=state,
        legal_actions=legal_actions_for_state(state),
        intervention_type="none",
        intervention_delta={},
        reference_action_values={},
        expected_direction="baseline",
        tags=["unit-test"],
        split="dev",
    )


def test_selecting_hand_enumerates_all_play_and_discard_subsets_and_preserves_baseline_order():
    state = _hand_state(8)
    actions = legal_actions_for_state(state)
    play = [action for action in actions if action.action == "play"]
    discard = [action for action in actions if action.action == "discard"]
    assert len(play) == 218
    assert len(discard) == 218
    assert len({action_key(action) for action in actions}) == len(actions)
    assert actions[0].to_dict() == {"action": "play", "arguments": {"cards": [0, 1, 2, 3, 4]}}
    assert actions[1].to_dict() == {"action": "discard", "arguments": {"cards": [0]}}


def test_public_hand_policy_emits_an_action_in_expanded_legal_set():
    case = _case(_hand_state(5))
    decision = PublicHandGreedyAgent().choose_action(case, repeat_index=0)
    assert decision.error is None
    assert decision.action is not None
    assert action_key(decision.action) in {action_key(action) for action in case.legal_actions}
    assert decision.metadata["hand_controller_version"] == "public_hand_heuristic_v2.0"


def test_public_hand_greedy_policy_uses_economy_policy_in_shop():
    state = _shop_state(consumable_count=2, consumable_limit=2)
    case = _case_for_shop(state)
    decision = PublicHandGreedyAgent().choose_action(case, repeat_index=0)
    assert decision.error is None
    assert decision.action is not None
    assert decision.action.action == "buy"
    assert decision.metadata["policy"] == "cheapest_affordable_then_next_round"


def _case_for_shop(state: dict) -> GameCase:
    return GameCase(
        case_id="g2-shop-unit-test",
        pair_id="g2-shop-unit-test",
        variant="base",
        checkpoint_hash="unit-test-hash",
        seed="unit-test-seed",
        ante=1,
        round=1,
        state_before=state,
        legal_actions=legal_actions_for_state(state),
        intervention_type="none",
        intervention_delta={},
        reference_action_values={},
        expected_direction="baseline",
        tags=["unit-test"],
        split="dev",
    )
