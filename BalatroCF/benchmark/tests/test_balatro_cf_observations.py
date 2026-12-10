import json

from balatro_cf.agents import AgentDecision, _prompt
from balatro_cf.full_game import _visible_observation, legal_actions_for_state
from balatro_cf.observations import OBSERVATION_SCHEMA_VERSION, agent_observation
from balatro_cf.runner import run_agent
from balatro_cf.schemas import ActionSpec, GameCase


def _playing_state(ids):
    return {
        "state": "SELECTING_HAND",
        "id": "non-card-runtime-id",
        "cards": {"cards": [{"id": "hidden-deck-id", "key": "c_2"}]},
        "hand": {
            "cards": [
                {"id": ids[0], "key": "c_2", "set": "Playing", "value": 2, "suit": "Clubs"},
                {"id": ids[1], "key": "c_3", "set": "Playing", "value": 3, "suit": "Clubs"},
                {"id": ids[2], "key": "c_4", "set": "Playing", "value": 4, "suit": "Clubs"},
                {"id": ids[3], "key": "c_5", "set": "Playing", "value": 5, "suit": "Clubs"},
                {"id": ids[4], "key": "c_6", "set": "Playing", "value": 6, "suit": "Clubs"},
            ]
        },
        "jokers": {"count": 0, "limit": 5, "cards": []},
        "round": {"discards_left": 2},
    }


def _case(state, actions=None):
    return GameCase(
        case_id="id-audit",
        pair_id="id-audit-pair",
        variant="base",
        checkpoint_hash="checkpoint-hash",
        seed="id-audit-seed",
        ante=1,
        round=1,
        state_before=state,
        legal_actions=actions or legal_actions_for_state(state),
        intervention_type="none",
        intervention_delta={},
        reference_action_values={},
        expected_direction="exploratory",
        tags=["unit-test"],
        split="dev",
    )


def _card_identity(card):
    return tuple(card.get(field) for field in ("key", "set", "value", "suit", "rank"))


def test_agent_view_removes_runtime_card_ids_only_and_does_not_mutate_source():
    first = _playing_state([11, 12, 13, 14, 15])
    second = _playing_state([101, 102, 103, 104, 105])
    normalized = agent_observation(first)

    assert normalized == agent_observation(second)
    assert first["hand"]["cards"][0]["id"] == 11
    assert normalized["hand"]["cards"][0] == {
        "key": "c_2", "set": "Playing", "value": 2, "suit": "Clubs"
    }
    assert normalized["hand"]["cards"][0]["key"] == "c_2"
    assert normalized["id"] == "non-card-runtime-id"
    assert "id" not in normalized["cards"]["cards"][0]


def test_id_removal_preserves_legal_actions_and_index_to_card_mapping():
    raw = _playing_state([11, 12, 13, 14, 15])
    view = agent_observation(raw)
    raw_actions = legal_actions_for_state(raw)
    view_actions = legal_actions_for_state(view)

    assert raw_actions == view_actions
    play = next(action for action in raw_actions if action.action == "play")
    indexes = play.arguments["cards"]
    assert [_card_identity(raw["hand"]["cards"][i]) for i in indexes] == [
        _card_identity(view["hand"]["cards"][i]) for i in indexes
    ]
    assert play.arguments == {"cards": [0, 1, 2, 3, 4]}


def test_shop_and_pack_action_indices_keep_their_targets_after_id_removal():
    shop = {
        "state": "SHOP",
        "money": 9,
        "jokers": {"count": 0, "limit": 5, "cards": []},
        "shop": {"cards": [
            {"id": 7, "key": "joker_jolly", "set": "JOKER", "cost": {"buy": 3}},
            {"id": 8, "key": "tarot_fool", "set": "Tarot", "cost": {"buy": 2}},
        ]},
    }
    shop_view = agent_observation(shop)
    shop_actions = legal_actions_for_state(shop)
    assert shop_actions == legal_actions_for_state(shop_view)
    buy = next(action for action in shop_actions if action.action == "buy")
    index = buy.arguments["card"]
    assert _card_identity(shop["shop"]["cards"][index]) == _card_identity(
        shop_view["shop"]["cards"][index]
    )

    pack = {
        "state": "SMODS_BOOSTER_OPENED",
        "pack": {"cards": [
            {"id": 21, "key": "c_7", "set": "Playing", "value": 7},
            {"id": 22, "key": "c_8", "set": "Playing", "value": 8},
        ]},
    }
    pack_view = agent_observation(pack)
    pack_actions = legal_actions_for_state(pack)
    assert pack_actions == legal_actions_for_state(pack_view)
    choose = next(action for action in pack_actions if action.arguments.get("card") == 0)
    assert _card_identity(pack["pack"]["cards"][0]) == _card_identity(
        pack_view["pack"]["cards"][choose.arguments["card"]]
    )


def test_prompt_changes_only_card_ids_and_keeps_action_arguments():
    first = _case(_playing_state([1, 2, 3, 4, 5]))
    second = _case(_playing_state([91, 92, 93, 94, 95]))
    first_prompt = _prompt(first)
    second_prompt = _prompt(second)
    assert first_prompt == second_prompt
    payload = json.loads(first_prompt)
    assert payload["legal_actions"] == [item.to_dict() for item in first.legal_actions]
    assert payload["legal_actions"][0] == {"action": "play", "arguments": {"cards": [0, 1, 2, 3, 4]}}
    assert all("id" not in card for card in payload["observation"]["hand"]["cards"])


def test_full_game_view_hides_deck_and_card_ids_but_preserves_other_ids():
    view = _visible_observation(_playing_state([1, 2, 3, 4, 5]))
    assert "cards" not in view
    assert view["id"] == "non-card-runtime-id"
    assert all("id" not in card for card in view["hand"]["cards"])


def test_shared_runner_passes_versioned_sanitized_copy_to_every_agent():
    raw_case = _case(_playing_state([31, 32, 33, 34, 35]))

    class CaptureAgent:
        agent_id = "capture"
        source = "test"

        def __init__(self):
            self.received = None

        def choose_action(self, case, *, repeat_index):
            self.received = case
            return AgentDecision(case.legal_actions[0], "{}")

    agent = CaptureAgent()
    runs = run_agent([raw_case], agent, repeats=1)
    assert agent.received.state_before["hand"]["cards"][0].get("id") is None
    assert raw_case.state_before["hand"]["cards"][0]["id"] == 31
    assert runs[0].model_config["observation_schema_version"] == OBSERVATION_SCHEMA_VERSION

