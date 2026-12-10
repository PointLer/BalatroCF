import importlib.util
import sys
from pathlib import Path

PATH = Path(__file__).with_name('r0_experiment.py')
spec = importlib.util.spec_from_file_location('r0', PATH)
r0 = importlib.util.module_from_spec(spec)
assert spec and spec.loader
sys.modules['r0'] = r0
spec.loader.exec_module(r0)


def test_three_stage_probabilities_and_reward_scale():
    env = r0.Environment('test', 0)
    assert abs(sum(r0.PROBS) - 1.0) < 1e-12
    assert all(0 <= env.reward(s) <= 1 for s in env.reachable() if s.t == 4)
    assert len([s for s in env.reachable() if s.t == 1]) == 21


def test_policy_values_below_oracle_and_performance_difference_identity():
    env = r0.Environment('test', 1)
    responder = r0.Responder(env)
    for policy in r0.policy_library()[:6]:
        y, _, audit = r0.evaluate_policy(env, responder, policy)
        assert y <= env.optimal_return() + 1e-9
        assert audit['identity_error'] < 1e-9


def test_candidate_action_contract_and_gamma_audit():
    env = r0.Environment('test', 2)
    responder = r0.Responder(env)
    candidates, attempts, _ = r0.construct_pool(env, responder, 'test', 2)
    assert len(candidates) >= 24
    for c in candidates:
        assert c.actions == env.legal(c.base) == env.legal(c.causal)
        assert len(c.actions) >= 2
        assert all(0 <= q <= 1 for q in c.q_base + c.q_causal)
        assert c.gamma >= -1e-12
    assert any(a['accepted'] for a in attempts)


def test_all_panel_methods_obey_state_response_budget():
    env = r0.Environment('test', 3)
    responder = r0.Responder(env)
    candidates, _, _ = r0.construct_pool(env, responder, 'test', 3)
    policies = r0.policy_library()
    responses, _ = r0.response_matrix(env, responder, policies, candidates)
    training = r0.training_view(policies, 'ratio', responses, lambda p: r0.evaluate_policy(env, responder, p), candidates)
    for budget in (12, 24):
        for method in r0.METHODS:
            panel = r0.select_panel(method, candidates, training, budget, 17)
            if method == 'TRAIN-MEAN':
                assert len(panel) == 0
                continue
            assert len(panel) * (2 if method.startswith('CF') else 1) == budget
            ids = [sid for c in panel for sid in (c.state_ids if method.startswith('CF') else c.state_ids[:1])]
            assert len(ids) == len(set(ids))
