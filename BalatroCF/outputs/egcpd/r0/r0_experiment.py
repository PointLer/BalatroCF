"""R0 exact-public bridge. One implementation, no model/RPC imports or calls."""
from __future__ import annotations

import argparse
import csv
import hashlib
import importlib.util
import itertools
import json
import math
import os
import platform
import random
import sys
import time
from collections import defaultdict
from dataclasses import asdict, dataclass, replace
from datetime import datetime, timezone
from functools import lru_cache
from pathlib import Path

import numpy as np
from scipy.stats import spearmanr

PROJECT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(PROJECT / 'benchmark/src'))
from balatro_cf.c_pred_pipeline import ProbeResponse, make_model_group_splits

MASTER = 20261008
PROBS = (0.6, 0.3, 0.1)
INITIAL_MONEY = (6, 8, 10, 12, 14, 16, 18)
DELTAS = (-6, -4, -2, 2, 4, 6)
METHODS = ('O-RAND', 'O-CRS', 'CF-RAND', 'CF-GAMMA', 'CF-OCC', 'CF-CRS', 'TRAIN-MEAN')
SCALE, GAMMA, RIDGE = 64., .05, .01
VERSION = 'R0-exact-three-stage-v1.0'


def dump(x):
    return json.dumps(x, sort_keys=True, separators=(',', ':'), ensure_ascii=False)


def digest(x):
    return hashlib.sha256(dump(x).encode()).hexdigest()


def seed(*parts):
    return int(digest([MASTER, *parts])[:16], 16)


def filehash(p):
    return hashlib.sha256(Path(p).read_bytes()).hexdigest()


def save(p, x):
    p.parent.mkdir(parents=True, exist_ok=True)
    with p.open('x', encoding='utf-8') as f:
        json.dump(x, f, ensure_ascii=False, indent=2)


def table(p, rows):
    if not rows:
        return
    with p.open('x', encoding='utf-8', newline='') as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0])); w.writeheader(); w.writerows(rows)


def stamp():
    return datetime.now(timezone.utc).isoformat()


@dataclass(frozen=True)
class Item:
    id: str
    price: int
    utility: int
    kind: str


@dataclass(frozen=True, order=True)
class State:
    t: int
    money: int
    held: tuple[str, ...]
    catalog: int


class Environment:
    """Public future distributions. State IDs name goods, not array positions."""
    def __init__(self, phase, batch, catalogs=None, kappa=None, beta=None):
        rng = random.Random(seed('task', phase, batch))
        self.task_id = f'{phase}-b{batch:02d}'
        if catalogs is None:
            catalogs = tuple(tuple(tuple(Item(f't{t}c{c}i{i}', rng.randint(1, 7), rng.randint(1, 9), rng.choice(('A', 'B')))
                                        for i in range(2)) for c in range(3)) for t in (1, 2, 3))
        self.catalogs = catalogs
        self.items = {item.id: item for stage in catalogs for catalog in stage for item in catalog}
        self.kappa = rng.choice((0, 4, 8, 12)) if kappa is None else kappa
        self.beta = rng.choice((0., .25, .5)) if beta is None else beta
        self.transitions = 0
        self.oracle_queries = set()
        self._q = lru_cache(None)(self._q_uncached)
        self._v = lru_cache(None)(self._v_uncached)

    def goods(self, state):
        return self.catalogs[state.t - 1][state.catalog]

    def legal(self, state):
        return tuple(sorted(item.id for item in self.goods(state) if item.price <= state.money)) + ('keep',)

    def after(self, state, action):
        if action not in self.legal(state):
            raise ValueError('illegal action')
        self.transitions += 1
        if action == 'keep':
            money, held = state.money, state.held
        else:
            item = self.items[action]
            money, held = state.money - item.price, tuple(sorted((*state.held, action)))
        return State(state.t + 1, money, held, -1)

    def successors(self, state, action):
        after = self.after(state, action)
        if after.t == 4:
            return ((1., after),)
        return tuple((p, replace(after, catalog=c)) for c, p in enumerate(PROBS))

    def reward(self, state):
        utility = sum(self.items[item].utility for item in state.held)
        types = {self.items[item].kind for item in state.held}
        value = (utility + self.kappa * int({'A', 'B'} <= types) + self.beta * state.money) / SCALE
        assert -1e-12 <= value <= 1. + 1e-12
        return value

    def roots(self):
        return tuple((p / len(INITIAL_MONEY), State(1, money, (), c))
                     for money in INITIAL_MONEY for c, p in enumerate(PROBS))

    def _q_uncached(self, state, action):
        self.oracle_queries.add((state, action))
        return sum(p * (self.reward(nxt) if nxt.t == 4 else self._v(nxt))
                   for p, nxt in self.successors(state, action))

    def _v_uncached(self, state):
        return max(self._q(state, action) for action in self.legal(state))

    def q(self, state):
        return {action: self._q(state, action) for action in self.legal(state)}

    def v(self, state):
        return self._v(state)

    def optimal_return(self):
        return sum(p * self.v(state) for p, state in self.roots())

    def reachable(self):
        levels = {1: {state for _, state in self.roots()}}
        for t in (1, 2):
            levels[t + 1] = {nxt for state in levels[t] for a in self.legal(state)
                             for _, nxt in self.successors(state, a)}
        states = set().union(*levels.values())
        if len(states) > 20000:
            raise RuntimeError(f'reachable-state limit {len(states)} > 20000')
        return states

    def public(self, state):
        return {'task_id': self.task_id, 't': state.t, 'money': state.money,
                'holdings': [asdict(self.items[x]) for x in state.held],
                'current_catalog': [asdict(x) for x in self.goods(state)],
                'future_catalog_distribution': [{'stage': t, 'probabilities': PROBS,
                   'catalogs': [[asdict(x) for x in catalog] for catalog in self.catalogs[t - 1]]}
                    for t in range(state.t + 1, 4)], 'kappa': self.kappa, 'beta': self.beta}

    def state_id(self, state):
        return digest([self.task_id, asdict(state)])

    def manifest(self):
        return {'task_id': self.task_id, 'catalogs': [[[asdict(i) for i in c] for c in t] for t in self.catalogs],
                'probabilities': PROBS, 'initial_money': INITIAL_MONEY, 'kappa': self.kappa, 'beta': self.beta}


@dataclass(frozen=True)
class Policy:
    id: str
    group: str
    kind: str
    param: float
    depth: int = 0


def policy_library():
    configs = [('ratio', 'ratio', (0., .5, 1.), 0),
               ('reserve', 'reserve', (0, 4, 8), 0),
               ('combo', 'combo', (0., .5, 1.), 0),
               ('planner', 'lookahead', (1, 2, 3), -1),
               ('planner', 'risk', (0.25, .5, 1.), 2),
               ('mixed', 'mixed', (0.25, .5, 1.), 0)]
    return [Policy(f'{kind}-{i}', group, kind, float(p), int(p) if depth == -1 else depth)
            for group, kind, params, depth in configs for i, p in enumerate(params)]


class Responder:
    """Policies access only public transition rules, never oracle Q/Gamma."""
    def __init__(self, env):
        self.env = env
        self.response_queries = set()
        self.planning_transitions = 0
        self._dist = lru_cache(None)(self._dist_uncached)
        self._plan = lru_cache(None)(self._plan_uncached)

    def immediate(self, state, action, combo_weight=0.):
        if action == 'keep':
            return 0.
        item = self.env.items[action]
        types = {self.env.items[x].kind for x in state.held}
        bonus = self.env.kappa if types and item.kind not in types and len(types) == 1 else 0.
        return item.utility + combo_weight * bonus - self.env.beta * item.price

    def _plan_uncached(self, state, depth, risk):
        scores = {}
        for action in self.env.legal(state):
            vals = []
            for p, nxt in self.env.successors(state, action):
                self.planning_transitions += 1
                if nxt.t == 4 or depth <= 1:
                    value = self.env.reward(nxt)
                else:
                    value = self._plan(nxt, depth - 1, risk)[0]
                vals.append((p, value))
            mean = sum(p * v for p, v in vals)
            variance = sum(p * (v - mean) ** 2 for p, v in vals)
            scores[action] = mean - risk * math.sqrt(max(0., variance))
        best = sorted(scores, key=lambda a: (-scores[a], a))[0]
        return scores[best], best

    def _dist_uncached(self, policy, state):
        legal = self.env.legal(state)
        if policy.kind == 'uniform_collector':
            return tuple((a, 1. / len(legal)) for a in legal)
        if policy.kind in ('lookahead', 'risk'):
            best = self._plan(state, policy.depth, policy.param if policy.kind == 'risk' else 0.)[1]
        else:
            scores = {}
            for a in legal:
                if a == 'keep':
                    scores[a] = 0.
                    continue
                item = self.env.items[a]
                if policy.kind == 'ratio':
                    scores[a] = item.utility / item.price ** policy.param - self.env.beta * item.price
                elif policy.kind == 'reserve':
                    scores[a] = (-1e6 if state.t < 3 and state.money - item.price < policy.param
                                 else self.immediate(state, a))
                elif policy.kind == 'combo':
                    scores[a] = self.immediate(state, a, policy.param)
                elif policy.kind == 'utility_collector':
                    scores[a] = item.utility
                else:
                    scores[a] = self.immediate(state, a)
            best = sorted(legal, key=lambda a: (-scores[a], a))[0]
        epsilon = policy.param if policy.kind == 'mixed' else 0.
        return tuple((a, (1. - epsilon) * int(a == best) + epsilon / len(legal)) for a in legal)

    def dist(self, policy, state):
        self.response_queries.add((policy.id, state))
        return self._dist(policy, state)


def occupancy(env, responder, policy):
    d = defaultdict(float)
    for p, state in env.roots():
        d[state] += p
    for t in (1, 2):
        for state, prob in list(d.items()):
            if state.t != t:
                continue
            for action, pa in responder.dist(policy, state):
                if pa == 0:
                    continue
                for ps, nxt in env.successors(state, action):
                    d[nxt] += prob * pa * ps
    return dict(d)


def evaluate_policy(env, responder, policy):
    """Complete task evaluator; target is independent of selected probes."""
    @lru_cache(None)
    def value(state):
        return sum(pa * sum(ps * (env.reward(nxt) if nxt.t == 4 else value(nxt))
                            for ps, nxt in env.successors(state, a))
                   for a, pa in responder.dist(policy, state) if pa > 0)
    full_y = sum(p * value(s) for p, s in env.roots())
    d = occupancy(env, responder, policy)
    decomposition = sum(prob * sum(pa * (env.v(s) - env.q(s)[a])
                                      for a, pa in responder.dist(policy, s)) for s, prob in d.items())
    optimum = env.optimal_return()
    assert full_y <= optimum + 1e-9
    assert abs(optimum - full_y - decomposition) < 1e-9
    assert all(abs(sum(prob for s, prob in d.items() if s.t == t) - 1.) < 1e-9 for t in (1, 2, 3))
    return full_y, d, {'Y': full_y, 'optimal_Y': optimum, 'regret_sum': decomposition,
                      'identity_error': abs(optimum - full_y - decomposition)}


@dataclass(frozen=True)
class Candidate:
    id: str
    base: State
    causal: State
    state_ids: tuple[str, str]
    actions: tuple[str, ...]
    q_base: tuple[float, ...]
    q_causal: tuple[float, ...]
    gamma: float
    source_probability: float


def construct_pool(env, responder, phase, batch, target=48, limit=240):
    reachable = env.reachable()
    collectors = (Policy('collector-uniform', 'collector', 'uniform_collector', 0),
                  Policy('collector-utility', 'collector', 'utility_collector', 0))
    ds = [occupancy(env, responder, p) for p in collectors]
    mass = {s: (ds[0].get(s, 0.) + ds[1].get(s, 0.)) / 6. for s in reachable}
    positive = {s: p for s, p in mass.items() if p > 0}
    assert abs(sum(positive.values()) - 1.) < 1e-9
    rng = random.Random(seed('candidate', phase, batch))
    # Exponential race gives a frozen weighted-without-replacement order.
    ordered = sorted(positive, key=lambda s: (-math.log(max(1e-15, rng.random())) / positive[s], s))
    index = defaultdict(set)
    for s in reachable:
        index[(s.t, s.held, s.catalog)].add(s.money)
    attempts, accepted = [], []
    for s in ordered[:limit]:
        parent_id = env.state_id(s)
        legal = env.legal(s)
        available = [d for d in DELTAS if s.money + d in index[(s.t, s.held, s.catalog)]
                     and env.legal(replace(s, money=s.money + d)) == legal]
        available.sort(key=lambda d: digest(['transform', parent_id, d]))
        reason = 'fewer_than_two_actions' if len(legal) < 2 else ('no_reachable_equal_action_transform' if not available else None)
        delta = available[0] if reason is None else None
        attempts.append({'attempt': len(attempts), 'parent_id': parent_id, 't': s.t, 'money': s.money,
                         'available_deltas': dump(available), 'chosen_delta': delta, 'accepted': reason is None,
                         'rejection_reason': reason, 'sampling_mass': positive[s]})
        if reason is not None:
            continue
        causal = replace(s, money=s.money + delta)
        q0, q1 = env.q(s), env.q(causal)
        qb, qc = tuple(q0[a] for a in legal), tuple(q1[a] for a in legal)
        gamma = min(max(qb) - a + max(qc) - b for a, b in zip(qb, qc))
        accepted.append(Candidate(parent_id, s, causal, (parent_id, env.state_id(causal)), legal, qb, qc, gamma, positive[s]))
        if len(accepted) == target:
            break
    return sorted(accepted, key=lambda c: c.id), attempts, len(reachable)


def quality(env, responder, policy, state):
    q = env.q(state); best = max(q.values())
    return 1. - sum(p * (best - q[a]) for a, p in responder.dist(policy, state))


def response_matrix(env, responder, plist, candidates):
    states = {s for c in candidates for s in (c.base, c.causal)}
    states = sorted(states)
    quality_map, probability_rows = {}, []
    for policy in plist:
        quality_map[policy.id] = {env.state_id(s): quality(env, responder, policy, s) for s in states}
        for s in states:
            probability_rows.append({'policy_id': policy.id, 'group': policy.group, 'state_id': env.state_id(s),
                                     'probabilities': responder.dist(policy, s),
                                     'quality': quality_map[policy.id][env.state_id(s)]})
    return quality_map, probability_rows


def group_weights(groups):
    counts = {g: groups.count(g) for g in set(groups)}
    return np.array([1. / len(counts) / counts[g] for g in groups])


def weighted_corr(x, y, w):
    x, y = np.asarray(x), np.asarray(y)
    xc, yc = x - np.dot(w, x), y - np.dot(w, y)
    denominator = math.sqrt(max(0., np.dot(w, xc * xc) * np.dot(w, yc * yc)))
    return float(np.dot(w, xc * yc) / denominator) if denominator > 1e-14 else 0.


@dataclass(frozen=True)
class TrainingView:
    policy_ids: tuple[str, ...]
    groups: tuple[str, ...]
    responses: dict[str, dict[str, float]]
    outcomes: tuple[float, ...]
    occupancy_weights: dict[str, float]


def feature(candidate, responses, pid, paired):
    ids = candidate.state_ids if paired else candidate.state_ids[:1]
    return sum(responses[pid][sid] for sid in ids) / len(ids)


def panel_average(panel, responses, pid, paired):
    return float(np.mean([feature(c, responses, pid, paired) for c in panel])) if panel else 0.


def select_panel(method, candidates, training, budget, panel_seed):
    if method == 'TRAIN-MEAN':
        return []
    paired = method.startswith('CF')
    n = budget // 2 if paired else budget
    candidates = list(candidates)
    if method == 'O-RAND':
        pools = {t: sorted([c for c in candidates if c.base.t == t], key=lambda c: digest([panel_seed, c.id])) for t in (1, 2, 3)}
        order = []
        while any(pools.values()):
            for t in (1, 2, 3):
                if pools[t]:
                    order.append(pools[t].pop(0))
    elif method == 'CF-RAND':
        order = sorted(candidates, key=lambda c: digest([panel_seed, c.id]))
    elif method == 'CF-GAMMA':
        order = sorted(candidates, key=lambda c: (-c.gamma, c.id))
    elif method == 'CF-OCC':
        order = sorted(candidates, key=lambda c: (-c.gamma * training.occupancy_weights[c.id], c.id))
    else:
        order = None
    selected, seen, selected_vectors = [], set(), []
    weights = group_weights(list(training.groups))
    while len(selected) < n:
        eligible = [c for c in (order or candidates) if c not in selected and not seen.intersection(c.state_ids)]
        if not eligible:
            raise ValueError(f'budget infeasible after shared state dedup: {method} {budget}')
        if order is not None:
            chosen = eligible[0]
        else:
            vectors = {c.id: [feature(c, training.responses, pid, paired) for pid in training.policy_ids] for c in eligible}
            scores = {}
            for c in eligible:
                vec = vectors[c.id]
                relevance = abs(weighted_corr(vec, training.outcomes, weights))
                redundancy = max((abs(weighted_corr(vec, old, weights)) for old in selected_vectors), default=0.)
                scores[c.id] = relevance - .5 * redundancy
            chosen = sorted(eligible, key=lambda c: (-scores[c.id], c.id))[0]
            selected_vectors.append(vectors[chosen.id])
        selected.append(chosen)
        # Same two-state dedup contract is applied to ordinary and paired panels.
        seen.update(chosen.state_ids)
    assert len(selected) * (2 if paired else 1) == budget
    return selected


def fit_ridge(x, y, groups):
    w = group_weights(list(groups)); x, y = np.asarray(x), np.asarray(y)
    mean = float(w @ x); ym = float(w @ y)
    scale = float(np.sqrt(w @ ((x - mean) ** 2)))
    z = (x - mean) / scale if scale > 1e-12 else np.zeros(len(x))
    slope = float((w @ (z * (y - ym))) / (w @ (z * z) + RIDGE))
    return {'feature_mean': mean, 'feature_scale': scale, 'intercept': ym, 'slope': slope,
            'lambda': RIDGE, 'objective': 'group_equal_weighted_mean_square_plus_lambda_slope_square'}


def predict(fitted, x):
    z = (x - fitted['feature_mean']) / fitted['feature_scale'] if fitted['feature_scale'] > 1e-12 else 0.
    raw = fitted['intercept'] + fitted['slope'] * z
    return float(raw), float(np.clip(raw, 0., 1.))


def training_view(plist, held, responses, evaluator, candidates):
    train = [p for p in plist if p.group != held]
    # Only training evaluators are called here. No test outcomes/d/source enter the view.
    results = {p.id: evaluator(p) for p in train}
    weights = group_weights([p.group for p in train])
    occ = {c.id: float(sum(w * (results[p.id][1].get(c.base, 0.) + results[p.id][1].get(c.causal, 0.)) / 2.
                          for w, p in zip(weights, train))) for c in candidates}
    return TrainingView(tuple(p.id for p in train), tuple(p.group for p in train),
                        {p.id: dict(responses[p.id]) for p in train},
                        tuple(results[p.id][0] for p in train), occ)


def fit_method(method, panel, training):
    paired = method.startswith('CF')
    x = [panel_average(panel, training.responses, pid, paired) for pid in training.policy_ids]
    return fit_ridge(x, training.outcomes, training.groups)


def cross_validation_predictions(env, candidates, plist, responses, evaluator, emit):
    groups = sorted({p.group for p in plist})
    split_rows = [ProbeResponse(p.group, p.id, c.id, c.id, 'money', 'base', 0., 0., True)
                  for p in plist for c in candidates]
    predictions, panels = [], []
    for held in groups:
        split = make_model_group_splits(split_rows, test_groups=[held], split_id=f'{env.task_id}-{held}')
        training = training_view(plist, held, responses, evaluator, candidates)
        test = [p for p in plist if p.group == held]
        assert set(training.groups) == set(split.train_model_groups)
        for budget in (12, 24):
            for method in METHODS:
                panel = select_panel(method, candidates, training, budget, seed('panel', env.task_id, held, method))
                fitted = fit_method(method, panel, training)
                provenance = {'batch_id': env.task_id, 'fold': held, 'budget': budget, 'method': method,
                              'train_policy_ids': training.policy_ids, 'test_policy_ids': [p.id for p in test],
                              'split': asdict(split), 'training_view_hash': digest(asdict(training)),
                              'panel': [c.id for c in panel], 'panel_hash': digest([c.id for c in panel]),
                              'fitted': fitted, 'logical_response_calls': budget if panel else 0}
                emit('selected_panels', provenance); panels.append(provenance)
                for p in test:
                    x = panel_average(panel, responses, p.id, method.startswith('CF'))
                    raw, clipped = predict(fitted, x)
                    row = {k: provenance[k] for k in ('batch_id', 'fold', 'budget', 'method', 'panel_hash', 'training_view_hash')}
                    row.update(policy_id=p.id, feature=x, prediction_raw=raw, prediction=clipped,
                               fitted_hash=digest(fitted), saved_utc=stamp())
                    emit('predictions_before_labels', row); predictions.append(row)
    return predictions, panels


def score_predictions(predictions, candidates, plist, responses, evaluator, env):
    # Invoked only after all batch prediction records were flushed/fsynced.
    external = {p.id: evaluator(p)[0] for p in plist}
    rows = []
    for row in predictions:
        p = row['policy_id']; paired = row['method'].startswith('CF')
        pool_score = np.mean([feature(c, responses, p, paired) for c in candidates])
        rows.append({**row, 'Y': external[p], 'abs_error': abs(row['prediction'] - external[p]),
                     'pool_quality': float(pool_score),
                     'compression_abs_error': abs(row['feature'] - pool_score) if row['method'] != 'TRAIN-MEAN' else None})
    return rows


def aggregate_metrics(rows):
    grouped = defaultdict(list)
    for row in rows:
        grouped[(row['batch_id'], row['fold'], row['budget'], row['method'])].append(row)
    out = []
    for (batch, fold, budget, method), items in sorted(grouped.items()):
        y, pred = [r['Y'] for r in items], [r['prediction'] for r in items]
        rank = float(spearmanr(y, pred).statistic) if len(set(y)) > 1 and len(set(pred)) > 1 else None
        out.append({'batch_id': batch, 'fold': fold, 'budget': budget, 'method': method,
                    'test_policies': len(items), 'MAE': float(np.mean([r['abs_error'] for r in items])),
                    'spearman': rank, 'compression_MAE': float(np.mean([r['compression_abs_error'] for r in items])) if method != 'TRAIN-MEAN' else None})
    return out


def compare(metrics):
    # First average all held-out rule groups within a batch.  A batch has one
    # row per leave-one-group-out fold; treating the last fold as the batch
    # score would make the comparison depend on dictionary order.
    bybatch = defaultdict(list)
    for r in metrics:
        bybatch[(r['batch_id'], r['method'], r['budget'])].append(r['MAE'])
    means = {k: float(np.mean(v)) for k, v in bybatch.items()}
    batches = sorted({k[0] for k in means})
    rng = np.random.default_rng(seed('bootstrap', 'R0'))
    indices = rng.integers(0, len(batches), size=(10000, len(batches)))
    summary, differences = [], []
    for budget in (12, 24):
        for method in METHODS:
            values = np.array([means[b, method, budget] for b in batches])
            ci = np.quantile(values[indices].mean(1), [.025, .975])
            summary.append({'method': method, 'budget': budget, 'MAE': float(values.mean()),
                            'batch_bootstrap_low': float(ci[0]), 'batch_bootstrap_high': float(ci[1]),
                            'effective_batches': len(batches)})
        for method, baseline in (('CF-CRS', 'O-CRS'), ('CF-GAMMA', 'CF-RAND'), ('CF-OCC', 'CF-GAMMA'),
                                 ('CF-CRS', 'CF-GAMMA'), ('CF-CRS', 'TRAIN-MEAN'), ('O-CRS', 'TRAIN-MEAN')):
            delta = np.array([means[b, method, budget] - means[b, baseline, budget] for b in batches])
            ci = np.quantile(delta[indices].mean(1), [.025, .975])
            differences.append({'method': method, 'baseline': baseline, 'budget': budget,
                                'delta_MAE': float(delta.mean()), 'bootstrap_low': float(ci[0]),
                                'bootstrap_high': float(ci[1]), 'wins': int((delta < -1e-12).sum()),
                                'ties': int((abs(delta) <= 1e-12).sum()), 'losses': int((delta > 1e-12).sum()),
                                'batches': len(batches)})
    return summary, differences


def history_hashes():
    roots = ('data', 'checkpoints', 'outputs/pilot_01', 'outputs/c_pilot_01', 'benchmark/outputs/pilot_01')
    return {str(p.relative_to(PROJECT)): filehash(p) for root in roots for p in sorted((PROJECT / root).rglob('*'))
            if p.is_file() and '__pycache__' not in p.parts}


def regression_checks():
    path = PROJECT / 'outputs/egcpd/run_20260929_s1_pilot/s1_pilot.py'
    spec = importlib.util.spec_from_file_location('legacy_exact_resource', path)
    old = importlib.util.module_from_spec(spec); spec.loader.exec_module(old)
    anchor = old.anchors()[0]
    expected = {'base': [6., 9., 10.], 'causal': [16., 9., 10.]}
    for branch in expected:
        actual = [old.query(anchor[branch], a) * old.SCALE for a in old.ACTIONS]
        tree = [old.confirm_tree(anchor[branch], a) * old.SCALE for a in old.ACTIONS]
        assert np.allclose(actual, expected[branch]) and np.allclose(actual, tree)
    return {'legacy_two_stage_hand_calculation': 'PASS', 'source': str(path), 'sha256': filehash(path)}


def freeze(run):
    run.mkdir(parents=True, exist_ok=False)
    config = {'version': VERSION, 'master_seed': MASTER, 'dev_batches': 5, 'confirm_batches': 20,
              'environment': {'stages': 3, 'catalogs_per_stage': 3, 'goods_per_catalog': 2, 'probabilities': PROBS,
                              'prices': [1, 7], 'utilities': [1, 9], 'types': ['A', 'B'],
                              'initial_money': INITIAL_MONEY, 'kappa': [0, 4, 8, 12], 'beta': [0, .25, .5], 'reward_scale': SCALE},
              'candidate_target': 48, 'candidate_parent_limit': 240, 'reachable_state_limit': 20000,
              'collector': 'equal mixture of normalized occupancy uniform-legal and immediate-base-utility',
              'transform_deltas': DELTAS, 'transform_choice': 'first hash order among reachable same-full-action-set values',
              'panel_dedup': 'both states unique across selected parents for EVERY method',
              'gamma_threshold': GAMMA, 'budgets': [12, 24], 'methods': METHODS,
              'CRS': 'abs group-weighted Pearson relevance minus .5 max abs redundancy; ties ascending ID',
              'ridge_lambda': RIDGE, 'ridge_objective': 'group-weighted MEAN square error + lambda*slope^2',
              'feature': 'mean fixed-scale local quality', 'Y': 'exact policy expected full-task return from uniform initial money x catalog probabilities',
              'split': 'leave-one-conservative-rule-group-out EVERY batch',
              'group_weights': 'equal group, equal config within group', 'clip': [0, 1],
              'confirmation_wall_limit_seconds': 1800, 'bootstrap_batches': 10000,
              'confirmed_results_can_change_configuration': False, 'model_calls': 0, 'new_balatro_runs': 0}
    save(run / 'r0_protocol_lock.json', config)
    for name in ('EXPERIMENT_PLAN.md', 'CODEX_NEXT_RUN.md', 'NEXT_PHASE_PLAN.md', 'AGENTS.md'):
        (run / (name.replace('.md', '_SNAPSHOT.md'))).write_bytes((PROJECT / name).read_bytes())
    save(run / 'policy_manifest.json', {'policies': [asdict(p) for p in policy_library()],
        'conservative_groups': sorted({p.group for p in policy_library()}),
        'grouping_note': 'all lookahead depth and risk variants share planner group',
        'formulas': {'ratio': 'utility/price^p - beta*price; keep=0',
                     'reserve': 'utility-beta*price if resulting cash >= threshold before last stage; otherwise -1e6; keep=0',
                     'combo': 'utility-beta*price + p*kappa when this purchase first completes A+B; keep=0',
                     'lookahead': 'public depth-limited expectation planning; terminal heuristic at depth boundary uses current holdings reward',
                     'risk': 'same planner depth 2, mean - p*std at public future catalog nodes',
                     'mixed': '(1-epsilon) immediate net-utility greedy + epsilon uniform legal'},
        'tie_break': 'ascending stable semantic action ID', 'optimal_policy_in_validation_library': False})
    save(run / 'protected_before.json', history_hashes())
    sources = [Path(__file__), PROJECT / 'benchmark/src/balatro_cf/c_pred_pipeline.py',
               PROJECT / 'outputs/egcpd/run_20260929_s1_pilot/s1_pilot.py',
               PROJECT / 'outputs/egcpd/r0/test_r0_experiment.py', PROJECT / 'EXPERIMENT_PLAN.md', PROJECT / 'CODEX_NEXT_RUN.md']
    save(run / 'source_fingerprints.json', {str(p): filehash(p) for p in sources})
    save(run / 'REGRESSION_CHECKS.json', regression_checks())
    save(run / 'RUN_MANIFEST.json', {'run_id': run.name, 'status': 'PROTOCOL_FROZEN_BEFORE_RESULTS', 'utc': stamp(),
         'cwd': str(Path.cwd()), 'python': sys.executable, 'python_version': sys.version,
         'platform': platform.platform(), 'protocol_hash': filehash(run / 'r0_protocol_lock.json'),
         'git_commit': 'NO_GIT_SOURCE_FINGERPRINTS_USED', 'source_hash': filehash(__file__),
         'reuse': {'two_stage_anchor_oracle': str(sources[2]), 'group_split_interface': str(sources[1]),
                   'CRS_ridge_three_stage_existing': 'not found in workspace; minimal R0 extension'},
         'new_balatro_runs': 0, 'model_calls': 0, 'command': 'python outputs/egcpd/r0/r0_experiment.py --run <run> --phase dev/confirm'})


def execute(run, phase):
    manifest = json.loads((run / 'RUN_MANIFEST.json').read_text(encoding='utf-8'))
    assert manifest['source_hash'] == filehash(__file__), 'Source changed after freeze; new run required'
    config = json.loads((run / 'r0_protocol_lock.json').read_text(encoding='utf-8'))
    assert filehash(run / 'r0_protocol_lock.json') == manifest['protocol_hash']
    if phase == 'confirm':
        assert (run / 'dev/COMPLETE.json').exists()
        assert (run / 'TEST_RESULTS.json').exists()
    out = run / phase; out.mkdir(exist_ok=False)
    start = time.perf_counter(); plist = policy_library()
    count = config['dev_batches'] if phase == 'dev' else config['confirm_batches']
    filenames = ('candidate_relations', 'selected_panels', 'predictions_before_labels', 'query_cost_ledger',
                 'task_definitions', 'raw_response_matrix', 'outcome_audit', 'candidate_attempts', 'post_label_diagnostics', 'split_provenance')
    handles = {name: (out / (name + '.jsonl')).open('x', encoding='utf-8') for name in filenames}
    def emit(name, row):
        handles[name].write(dump(row) + '\n')
    scored_all, metrics, costs, pool_stats = [], [], [], []
    completed, timeout = 0, False
    try:
        for batch in range(count):
            if time.perf_counter() - start >= 1800:
                timeout = True; break
            t0 = time.perf_counter(); env = Environment(phase, batch); responder = Responder(env)
            emit('task_definitions', env.manifest())
            candidates, attempts, nstates = construct_pool(env, responder, phase, batch)
            if len(candidates) < 24:
                raise ValueError(f'{env.task_id}: insufficient different parents {len(candidates)}')
            responses, raw_responses = response_matrix(env, responder, plist, candidates)
            for row in attempts:
                emit('candidate_attempts', {'batch_id': env.task_id, **row})
            for c in candidates:
                emit('candidate_relations', {'batch_id': env.task_id, 'parent_id': c.id,
                     'base': env.public(c.base), 'causal': env.public(c.causal), 'state_ids': c.state_ids,
                     'actions': c.actions, 'q_base': c.q_base, 'q_causal': c.q_causal, 'gamma': c.gamma,
                     'D': [((c.q_causal[i]-c.q_causal[j])-(c.q_base[i]-c.q_base[j])) for i in range(len(c.actions)) for j in range(i+1, len(c.actions))],
                     'category': 'STRONG_CONTRAST' if c.gamma > GAMMA else 'OTHER_RETAINED', 'reference': 'EXACT_PUBLIC',
                     'source_probability': c.source_probability, 'reachability': 'both branches in complete reachable support'})
            for row in raw_responses:
                emit('raw_response_matrix', {'batch_id': env.task_id, **row})
            evaluations = {}
            def evaluator(p):
                if p.id not in evaluations:
                    evaluations[p.id] = evaluate_policy(env, responder, p)
                return evaluations[p.id]
            predictions, panels = cross_validation_predictions(env, candidates, plist, responses, evaluator, emit)
            # Durable prediction gate, before any held-out scoring API is called.
            handles['predictions_before_labels'].flush(); os.fsync(handles['predictions_before_labels'].fileno())
            prediction_hash = filehash(out / 'predictions_before_labels.jsonl')
            rows = score_predictions(predictions, candidates, plist, responses, evaluator, env)
            scored_all.extend(rows); metrics.extend(aggregate_metrics(rows))
            for p in plist:
                ev = evaluator(p)
                emit('outcome_audit', {'batch_id': env.task_id, 'policy_id': p.id, 'group': p.group,
                                     **ev[2], 'prediction_file_hash_at_unlock': prediction_hash, 'label_unlock_utc': stamp()})
            for panel in panels:
                emit('split_provenance', {k: panel[k] for k in ('batch_id','fold','method','budget','split','training_view_hash','panel_hash')})
                chosen = [next(c for c in candidates if c.id == cid) for cid in panel['panel']]
                tests = [p for p in plist if p.group == panel['fold']]
                vectors = [[feature(c, responses, p.id, panel['method'].startswith('CF')) for p in tests] for c in chosen]
                emit('post_label_diagnostics', {'batch_id': env.task_id, 'fold': panel['fold'], 'method': panel['method'],
                    'budget': panel['budget'], 'mean_Gamma': float(np.mean([c.gamma for c in chosen])) if chosen else None,
                    'stages': sorted({c.base.t for c in chosen}), 'local_response_variance': float(np.mean([np.var(v) for v in vectors])) if vectors else None,
                    'identical_local_quality_fraction': float(np.mean([max(v)-min(v) < 1e-12 for v in vectors])) if vectors else None,
                    'test_occupancy_diagnostic_only': float(np.mean([(evaluator(p)[1].get(c.base,0)+evaluator(p)[1].get(c.causal,0))/2 for c in chosen for p in tests])) if chosen else None})
            for s, a in sorted(env.oracle_queries):
                emit('query_cost_ledger', {'batch_id': env.task_id, 'kind': 'distinct_oracle_state_action', 'state_id': env.state_id(s), 'action': a, 'physical_queries': 1})
            for pid, s in sorted(responder.response_queries):
                emit('query_cost_ledger', {'batch_id': env.task_id, 'kind': 'cached_policy_state_response', 'policy_id': pid, 'state_id': env.state_id(s), 'physical_queries': 1})
            costs.append({'batch_id': env.task_id, 'reachable_states': nstates, 'parents_attempted': len(attempts), 'parents_accepted': len(candidates),
                          'oracle_state_action_queries': len(env.oracle_queries), 'cached_policy_state_responses': len(responder.response_queries),
                          'planning_transitions': responder.planning_transitions, 'environment_transition_calls': env.transitions,
                          'candidate_response_matrix_states': len({sid for c in candidates for sid in c.state_ids})*len(plist),
                          'wall_seconds': time.perf_counter()-t0})
            pool_stats.append({'batch_id': env.task_id, 'candidate_count': len(candidates), 'strong_count': sum(c.gamma>GAMMA for c in candidates),
                               'Gamma_mean': float(np.mean([c.gamma for c in candidates])), 'Y_min': min(ev[0] for ev in evaluations.values()),
                               'Y_max': max(ev[0] for ev in evaluations.values()), 'state_count': nstates})
            completed += 1
            for f in handles.values():
                f.flush()
            print(f'{phase} batch {completed}/{count}: parents={len(candidates)}, states={nstates}, wall={time.perf_counter()-start:.1f}s', flush=True)
    finally:
        for f in handles.values():
            f.close()
    table(out / 'prediction_results.csv', scored_all)
    table(out / 'metrics_by_batch_fold_budget.csv', metrics)
    table(out / 'query_cost_summary.csv', costs)
    table(out / 'candidate_funnel.csv', pool_stats)
    summary, differences = compare(metrics)
    table(out / 'method_summary.csv', summary); table(out / 'paired_method_differences.csv', differences)
    save(out / 'cost_summary.json', {'wall_seconds': time.perf_counter()-start, 'completed_batches': completed,
         'physical_oracle_queries': sum(c['oracle_state_action_queries'] for c in costs),
         'physical_policy_state_responses': sum(c['cached_policy_state_responses'] for c in costs),
         'planning_transitions': sum(c['planning_transitions'] for c in costs),
         'new_system_marginal_logical_responses': [12,24], 'full_matrix_is_research_cost_not_free': True,
         'selector_calibration': 'full candidate responses and complete-task Y for training groups in each fold',
         'model_calls': 0, 'new_balatro_runs': 0, 'api_cost': 0})
    after = history_hashes(); before = json.loads((run / 'protected_before.json').read_text(encoding='utf-8'))
    assert before == after, 'Protected history changed'
    save(out / 'COMPLETE.json', {'completed': completed, 'planned': count, 'status': 'PARTIAL_TIMEOUT' if timeout else 'COMPLETE',
                               'wall_seconds': time.perf_counter()-start, 'history_files':len(before),'history_unchanged':True,
                               'source_unchanged':manifest['source_hash']==filehash(__file__)})
    print(dump({'status':'COMPLETE' if not timeout else 'PARTIAL', 'summary':summary,'differences':differences}), flush=True)


if __name__ == '__main__':
    parser = argparse.ArgumentParser(); parser.add_argument('--run', type=Path, required=True)
    parser.add_argument('--phase', choices=('freeze','dev','confirm'), required=True)
    args = parser.parse_args(); run = args.run.resolve()
    if args.phase == 'freeze':
        freeze(run)
    else:
        execute(run,args.phase)
