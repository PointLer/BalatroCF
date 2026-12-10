from balatro_cf.rollout import FrozenRandomHandPolicy


class FakeClient:
    def __init__(self):
        self.state = {
            "state": "SHOP",
            "money": 5,
            "round": {"chips": 0},
            "blinds": {"small": {"status": "SELECT", "score": 100}},
        }

    def gamestate(self):
        return self.state

    def execute(self, action, arguments=None):
        del arguments
        if action == "next_round":
            self.state = {
                **self.state,
                "state": "BLIND_SELECT",
                "blinds": {"small": {"status": "CURRENT", "score": 100}},
            }
        elif action == "select":
            self.state = {
                **self.state,
                "state": "SELECTING_HAND",
                "hand": {"cards": list(range(8))},
            }
        elif action == "play":
            self.state = {**self.state, "state": "ROUND_EVAL", "money": 7}
        elif action == "cash_out":
            self.state = {**self.state, "state": "SHOP"}
        return self.state


def test_frozen_policy_reaches_two_blind_horizon():
    outcome = FrozenRandomHandPolicy().run(
        FakeClient(), horizon_blinds=2, policy_seed=123
    )
    assert outcome.cleared_two_blinds is True
    assert outcome.terminal_chip_ratio == 1.0
    assert outcome.normalized_economy == 7 / 25
