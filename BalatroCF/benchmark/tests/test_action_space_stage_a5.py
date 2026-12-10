import json

from balatro_cf.action_space import (
    ACTION_SPACE_VERSION,
    ARCHIVED_RPC_METHODS,
    ActionStatus,
    DecisionKind,
    assess_action,
    classify_decision,
    enumerate_action_assessments,
    semantic_state_hash,
    stage_a5_legal_actions_for_state,
    stage_a5_observation,
)
from balatro_cf.canonical import state_hash
from balatro_cf.decision_capture import DecisionTraceRecorder, StratifiedCheckpointSampler
from balatro_cf.full_game import run_full_game
from balatro_cf.schemas import ActionSpec, action_key


def _shop_state():
    return {
        "state": "SHOP",
        "id": "unstable-state-id",
        "seed": "must-not-reach-agent",
        "money": 12,
        "round": {"reroll_cost": 5},
        "shop": {
            "cards": [{"id": 500, "key": "j_test", "set": "JOKER", "cost": {"buy": 5}}]
        },
        "packs": {"cards": [{"id": 501, "key": "p_arcana", "set": "Booster", "cost": {"buy": 6}}]},
        "vouchers": {"cards": [{"id": 502, "key": "v_test", "cost": {"buy": 10}}]},
        "jokers": {
            "count": 1,
            "limit": 5,
            "cards": [{"id": 503, "key": "j_owned", "eternal": False}],
        },
        "consumables": {"count": 1, "limit": 2, "cards": [{"id": 504, "key": "c_fool"}]},
        "cards": {"cards": [{"id": 505, "key": "hidden_deck_card"}]},
    }


def test_stage_a5_observation_hides_seed_deck_and_runtime_ids_but_keeps_public_identity():
    state = _shop_state()
    view = stage_a5_observation(state)
    assert "seed" not in view
    assert "id" not in view
    assert "cards" not in view
    assert view["shop"]["cards"][0]["key"] == "j_test"
    assert "id" not in view["shop"]["cards"][0]
    assert state["shop"]["cards"][0]["id"] == 500
    assert state["id"] == "unstable-state-id"


def test_shop_surface_separates_rule_validated_from_state_specific_candidates():
    assessments = enumerate_action_assessments(_shop_state())
    by_key = {item.action.action + str(item.action.arguments): item for item in assessments}
    assert by_key["buy{'card': 0}"].status == ActionStatus.RULE_VALIDATED
    assert by_key["buy{'pack': 0}"].status == ActionStatus.RULE_VALIDATED
    assert by_key["buy{'voucher': 0}"].status == ActionStatus.RULE_VALIDATED
    assert by_key["reroll{}"].status == ActionStatus.RULE_VALIDATED
    assert by_key["sell{'joker': 0}"].status == ActionStatus.CANDIDATE
    assert by_key["sell{'consumable': 0}"].status == ActionStatus.CANDIDATE
    assert by_key["use{'consumable': 0}"].status == ActionStatus.CANDIDATE
    assert "seed" not in stage_a5_observation(_shop_state())
    provider_actions = stage_a5_legal_actions_for_state(_shop_state())
    assert ActionSpec("buy", {"pack": 0}) in provider_actions
    assert ActionSpec("sell", {"joker": 0}) not in provider_actions


def test_rpc_method_presence_does_not_verify_booster_card_selection():
    state = {"state": "SMODS_BOOSTER_OPENED", "pack": {"cards": [{"key": "c_2"}]}}
    # The archived discovery document omitted `pack`; the live-verified
    # Stage A.5 surface adds it explicitly rather than changing that archive.
    assessment = assess_action(
        state,
        ActionSpec("pack", {"card": 0}),
        rpc_methods=ARCHIVED_RPC_METHODS,
    )
    assert assessment.status == ActionStatus.REJECTED
    assert "absent from pinned discovery" in assessment.reason


def test_live_verified_pack_surface_is_phase_and_index_scoped():
    state = {
        "state": "SMODS_BOOSTER_OPENED",
        "pack": {"cards": [{"key": "c_2", "set": "Playing"}]},
        "hand": {"cards": [{"key": "H_2"}]},
    }
    selected = assess_action(state, ActionSpec("pack", {"card": 0}))
    skipped = assess_action(state, ActionSpec("pack", {"skip": True}))
    assert selected.status == ActionStatus.RULE_VALIDATED
    assert skipped.status == ActionStatus.RULE_VALIDATED
    assert assess_action(state, ActionSpec("pack", {"card": 1})).status == ActionStatus.REJECTED
    assert assess_action(state, ActionSpec("pack", {"skip": False})).status == ActionStatus.REJECTED
    assert assess_action(
        {**state, "state": "SHOP"}, ActionSpec("pack", {"card": 0})
    ).status == ActionStatus.REJECTED
    assert ActionSpec("pack", {"card": 0}) in stage_a5_legal_actions_for_state(state)
    assert ActionSpec("pack", {"skip": True}) in stage_a5_legal_actions_for_state(state)


def test_pack_target_arguments_are_index_checked_but_not_invented():
    state = {
        "state": "SMODS_BOOSTER_OPENED",
        "pack": {"cards": [{"key": "c_aura", "set": "Tarot"}]},
        "hand": {"cards": [{"key": "H_2"}]},
    }
    # The candidate is structurally well-formed; card-specific target rules
    # remain outside this generic checker and the engine is authoritative.
    assert assess_action(state, ActionSpec("pack", {"card": 0, "targets": [0]})).status == ActionStatus.CANDIDATE
    assert assess_action(state, ActionSpec("pack", {"card": 0, "targets": [1]})).status == ActionStatus.REJECTED
    assert assess_action(state, ActionSpec("pack", {"card": 0, "targets": [0, 0]})).status == ActionStatus.REJECTED


def test_shop_buy_checks_phase_index_capacity_and_engine_evidence_exactly():
    state = _shop_state()
    buy = ActionSpec("buy", {"card": 0})
    key = (state_hash(state), action_key(buy))
    assert assess_action(state, ActionSpec("buy", {"card": 9})).status == ActionStatus.REJECTED
    assert assess_action(state, ActionSpec("buy", {"card": 0, "pack": 0})).status == ActionStatus.REJECTED
    assert assess_action(state, buy, engine_verified_pairs={key}).status == ActionStatus.ENGINE_VERIFIED
    other_hidden_state = {**state, "seed": "different-hidden-seed"}
    assert semantic_state_hash(other_hidden_state) == semantic_state_hash(state)
    assert assess_action(other_hidden_state, buy, engine_verified_pairs={key}).status == ActionStatus.RULE_VALIDATED


def test_shop_purchase_respects_full_slots_and_unknown_slot_exceptions():
    full = _shop_state()
    full["jokers"] = {"count": 5, "limit": 5, "cards": []}
    assert assess_action(full, ActionSpec("buy", {"card": 0})).status == ActionStatus.REJECTED
    full["shop"]["cards"][0]["edition"] = "negative"
    assert assess_action(full, ActionSpec("buy", {"card": 0})).status == ActionStatus.CANDIDATE
    full["jokers"] = {"count": "unknown", "limit": 5, "cards": []}
    assert assess_action(full, ActionSpec("buy", {"card": 0})).status == ActionStatus.CANDIDATE


def test_play_and_discard_parameters_are_checked_without_changing_card_indices():
    state = {
        "state": "SELECTING_HAND",
        "hand": {"highlighted_limit": 5, "cards": [{"key": f"c_{i}"} for i in range(6)]},
        "round": {"hands_left": 2, "discards_left": 1},
    }
    assert assess_action(state, ActionSpec("play", {"cards": [0, 2, 4]})).status == ActionStatus.RULE_VALIDATED
    assert assess_action(state, ActionSpec("discard", {"cards": [0, 0]})).status == ActionStatus.REJECTED
    assert assess_action(state, ActionSpec("play", {"cards": [6]})).status == ActionStatus.REJECTED
    assert assess_action(state, ActionSpec("play", {"cards": [True]})).status == ActionStatus.REJECTED
    state["round"]["hands_left"] = 0
    assert assess_action(state, ActionSpec("play", {"cards": [0]})).status == ActionStatus.REJECTED


def test_decision_kind_marks_one_action_forced_and_unknown_options_unverified():
    forced = [assess_action({"state": "SHOP"}, ActionSpec("next_round"))]
    assert classify_decision(forced) == DecisionKind.FORCED_TRANSITION
    partial = enumerate_action_assessments({"state": "SHOP", "money": 1, "shop": {"cards": []}})
    assert classify_decision(partial) == DecisionKind.FORCED_TRANSITION


def test_sampler_stratifies_by_ante_phase_action_categories_and_respects_cap():
    sampler = StratifiedCheckpointSampler(max_checkpoints_per_root=2)
    assert sampler.select("seedA", ante=1, phase="SHOP", categories=["buy", "next_round"])
    assert not sampler.select("seedA", ante=1, phase="SHOP", categories=["buy", "next_round"])
    assert sampler.select("seedA", ante=1, phase="SELECTING_HAND", categories=["play"])
    assert not sampler.select("seedA", ante=2, phase="SHOP", categories=["buy"])


def test_decision_recorder_persists_separate_agent_and_engine_views(tmp_path):
    state = _shop_state()
    recorder = DecisionTraceRecorder(
        tmp_path,
        environment_version="fixture-only",
        policy_version="test-policy-v1",
        sampler=StratifiedCheckpointSampler(max_checkpoints_per_root=0),
    )
    handle = recorder.begin(
        client=None,
        raw_state=state,
        proposed_actions=[ActionSpec("next_round")],
        root_id="private-seed-root",
        seed="dev-seed-not-for-agent",
        policy_id="test-policy",
        step=3,
    )
    record = recorder.finish(
        handle,
        selected_action=ActionSpec("next_round"),
        successor_state={"state": "BLIND_SELECT", "ante_num": 1},
        rpc_seconds=0.01,
        decision_seconds=0.02,
    )
    visible = json.loads((tmp_path / "observations" / f"{handle.state_id}.json").read_text())
    engine = json.loads((tmp_path / "engine_states" / f"{handle.state_id}.json").read_text())
    assert ACTION_SPACE_VERSION == record["action_space_version"]
    assert "seed" not in visible and "cards" not in visible
    assert engine["seed"] == "must-not-reach-agent"
    assert record["policy_id"] == "test-policy"
    assert record["seed"] == "dev-seed-not-for-agent"
    assert record["root_id"] == "private-seed-root"
    assert record["selected_action"] == {"action": "next_round", "arguments": {}}
    assert record["action_verification_status"] == "RULE_VALIDATED"


def test_full_game_optional_stage_a5_hooks_capture_a_multistep_fixture_trace(tmp_path):
    class FixtureClient:
        def execute(self, action, arguments=None):
            if action == "menu":
                return {"state": "MENU"}
            if action == "start":
                return {"state": "SHOP", "ante_num": 1, "money": 0, "shop": {"cards": []}}
            if action == "next_round":
                return {"state": "BLIND_SELECT", "ante_num": 1, "blinds": {"current": {"key": "boss"}}}
            if action == "select":
                return {"state": "GAME_OVER", "ante_num": 1, "won": False}
            raise AssertionError(f"unexpected fixture action: {action}")

    class FirstActionAgent:
        agent_id = "fixture-rule"
        source = "fixture-only"

        def choose_action(self, case, *, repeat_index):
            from balatro_cf.agents import AgentDecision

            return AgentDecision(case.legal_actions[0], "fixture")

    recorder = DecisionTraceRecorder(
        tmp_path,
        environment_version="fixture-only",
        policy_version="test-policy-v1",
        sampler=StratifiedCheckpointSampler(max_checkpoints_per_root=0),
    )
    result = run_full_game(
        FixtureClient(),
        FirstActionAgent(),
        seed="fixture-seed",
        max_steps=4,
        action_provider=stage_a5_legal_actions_for_state,
        observation_builder=stage_a5_observation,
        decision_recorder=recorder,
    )
    records = [json.loads(line) for line in (tmp_path / "decision_trace_manifest.jsonl").read_text().splitlines()]
    assert result.outcome == "loss"
    assert result.environment_steps == 2
    assert [row["phase"] for row in records] == ["SHOP", "BLIND_SELECT", "GAME_OVER"]
    assert records[-1]["decision_type"] == "TERMINAL"
    assert records[-1]["action_verification_status"] == "TERMINAL"
    assert all(row["successor_state_hash"] for row in records)
    assert all(row["seed"] == "fixture-seed" for row in records)
