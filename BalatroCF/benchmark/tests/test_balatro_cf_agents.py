import pytest

from balatro_cf.agents import parse_decision


def test_decision_parser_accepts_fenced_json():
    action = parse_decision(
        '```json\n{"action":"next_round","arguments":{}}\n```'
    )
    assert action.action == "next_round"
    assert action.arguments == {}


def test_decision_parser_maps_legal_action_index():
    from balatro_cf.schemas import ActionSpec

    legal = [ActionSpec("buy", {"card": 0}), ActionSpec("next_round", {})]
    assert parse_decision('{"legal_action_index":1}', legal) == legal[1]


def test_decision_parser_rejects_out_of_range_index():
    from balatro_cf.schemas import ActionSpec

    with pytest.raises(ValueError, match="out of range"):
        parse_decision('{"legal_action_index":4}', [ActionSpec("next_round", {})])


def test_decision_parser_rejects_plain_text():
    with pytest.raises(ValueError, match="no JSON"):
        parse_decision("I would buy the joker")
