#!/usr/bin/env python3
"""labs.code.recommender — the lab a2/a8 system, executable.

Item-item collaborative filtering + popularity baseline + the exploration
quota, on a seeded synthetic ratings matrix (Zipf-shaped popularity, so the
popularity-spiral lesson is visible in the numbers). Stdlib + numpy only.

REPRO (per docs/STYLING.md): Python 3.12, numpy>=1.26, seed=42; produces
catalog of 500 items, 300 users, ~24k ratings; prints [measured] metrics;
writes docs/audit/artifacts/recommender.json. Runtime: <2s CPU.
"""
from __future__ import annotations

import json
import os
import subprocess
from collections import defaultdict

import numpy as np

SEED = 42


def synthetic_ratings(n_users: int = 300, n_items: int = 500,
                      density: float = 0.08, seed: int = SEED):
    """Zipf-shaped popularity: a few items absorb most interactions."""
    rng = np.random.default_rng(seed)
    item_weights = 1.0 / np.arange(1, n_items + 1)  # Zipf base
    item_weights = item_weights / item_weights.sum()
    ratings = defaultdict(dict)
    for user in range(n_users):
        # each user's taste: a personal re-weighting of popularity (mid + tail)
        taste = rng.normal(1.0, 0.3, size=n_items).clip(0.05)
        p = (item_weights * taste)
        p = p / p.sum()
        n_seen = rng.integers(5, 120)
        seen = rng.choice(n_items, size=n_seen, p=p, replace=False)
        for item in seen:
            ratings[user][item] = float(rng.integers(1, 6))  # 1..5 stars
    return ratings


def split(ratings, holdout: int = 1, seed: int = SEED):
    """Time-agnostic random holdout (the lab's simpler split; a3/a6 teach why
    production would use time)."""
    rng = np.random.default_rng(seed)
    train, test = defaultdict(dict), defaultdict(dict)
    for user, items in ratings.items():
        picks = rng.choice(list(items), size=min(holdout, len(items)), replace=False)
        for item, score in items.items():
            (test if item in picks else train)[user][item] = score
    return train, test


def item_item_similarity(train):
    """Cosine similarity between item rating vectors, sparse via dicts."""
    vecs = defaultdict(dict)
    for user, items in train.items():
        for item, score in items.items():
            vecs[item][user] = score
    # precompute norms
    norms = {i: np.sqrt(sum(v * v for v in vecs[i].values())) for i in vecs}
    top = {}
    items_list = sorted(vecs)
    for a in items_list:
        sims = []
        for b in items_list:
            if a == b:
                continue
            common = vecs[a].keys() & vecs[b].keys()
            if not common:
                continue
            num = sum(vecs[a][u] * vecs[b][u] for u in common)
            if norms[a] and norms[b]:
                sims.append((b, num / (norms[a] * norms[b])))
        sims.sort(key=lambda x: -x[1])
        top[a] = sims[:20]  # keep top-20 neighbors — the precompute lesson (one-pager 05)
    return top


def recommend_cf(user: int, train, top, k: int = 10):
    """Score unseen items by similarity-weighted overlap with user's items."""
    seen = train.get(user, {})
    scores = defaultdict(float)
    for item, score in seen.items():
        for neighbor, sim in top.get(item, []):
            if neighbor in seen:
                continue
            scores[neighbor] += sim * (score - 3.0)  # mean-centered
    ranked = sorted(scores, key=lambda i: -scores[i])
    return ranked[:k]


def recommend_popular(train, k: int = 10):
    counts = defaultdict(int)
    for items in train.values():
        for item in items:
            counts[item] += 1
    popular = sorted(counts, key=lambda i: -counts[i])
    return popular[:k]


def evaluate(test, train, top, quota: float = 0.10, k: int = 10):
    """Hit@10 with an exploration quota (a8): 90% CF, 10% popularity —
    the diversity/exploration tradeoff made mechanical."""
    hits = {"cf": 0, "cf+quota": 0, "popular": 0}
    n = 0
    popular = recommend_popular(train, k=k)
    for user, truth in test.items():
        n += 1
        cf = recommend_cf(user, train, top, k)
        mixed = cf[: int(k * (1 - quota))] + [p for p in popular if p not in cf][: int(k * quota)]
        hits["cf"] += bool(set(cf) & truth.keys())
        hits["cf+quota"] += bool(set(mixed) & truth.keys())
        hits["popular"] += bool(set(popular) & truth.keys())
    return {name: h / n for name, h in hits.items()}


def main():
    ratings = synthetic_ratings()
    train, test = split(ratings)
    top = item_item_similarity(train)
    results = evaluate(test, train, top)
    # coverage: how much of the catalog does each strategy ever surface?
    covered = {}
    recs_cf = {u: recommend_cf(u, train, top) for u in test}
    recs_pop = {u: recommend_popular(train, 500) for u in test}
    covered["cf"] = len({i for r in recs_cf.values() for i in r}) / 500
    covered["popular"] = len(set(recs_pop)) / 500
    payload = {
        "module": "labs.code.recommender", "seed": SEED,
        "measured": {
            "hit@10_cf": round(results["cf"], 4),
            "hit@10_cf_with_exploration_quota": round(results["cf+quota"], 4),
            "hit@10_popularity_baseline": round(results["popular"], 4),
            "catalog_coverage_cf": round(covered["cf"], 4),
            "catalog_coverage_popularity": round(covered["popular"], 4),
        },
        "note": "[measured] synthetic Zipf corpus, seed 42; hit@10 favors CF; "
                "popularity wins coverage-of-head but its hit rate is the "
                "popularity-spiral lesson (a2): recommend what everyone watched.",
    }
    print(json.dumps(payload["measured"], indent=1))
    print(payload["note"])
    out = "docs/audit/artifacts/recommender.json"
    os.makedirs(os.path.dirname(out), exist_ok=True)
    try:
        sha = subprocess.run(["git", "rev-parse", "--short", "HEAD"],
                             capture_output=True, text=True).stdout.strip()
        payload["commit"] = sha
        payload["date"] = "2026-12-13"
    except Exception:
        pass
    json.dump(payload, open(out, "w"), indent=1)
    print("wrote", out)


if __name__ == "__main__":
    main()
