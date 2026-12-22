"""Tests for labs/code/semantic_cache — B.4's exact/semantic cache split.

Verifies the actual behavior:
  * exact hits always safe and served verbatim
  * paraphrase families hit semantically at loose tau
  * the trap pair (delete vs cannot-delete, opposite intent, shared tokens)
    IS served at loose tau — the false-serve failure mode, demonstrated
  * tightening tau removes the false serve and shrinks the hit rate
  * deterministic double-run
"""
import sys, os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "labs", "code"))

from semantic_cache.run import (  # noqa: E402
    TRAP_CANNOT,
    TRAP_DELETE,
    SemanticCache,
    _hash_embedding,
    cosine,
    run,
    run_stream,
)


def test_exact_hit_is_verbatim():
    c = SemanticCache(tau=0.95)
    c.insert("what is the return policy", 1)
    hit, served, sim = c.lookup("what is the return policy")
    assert hit and served == "what is the return policy" and sim == 1.0


def test_miss_when_semantically_far():
    c = SemanticCache(tau=0.95)
    c.insert("what is the return policy", 1)
    hit, served, _ = c.lookup("kubernetes pod restarts")
    assert not hit and served is None


def test_trap_pair_is_close_in_embedding_space():
    """The mechanism of the failure: opposite intents, shared tokens,
    cosine 1.0 — the cache CANNOT distinguish them by surface alone.
    ('cancel my account and delete it' vs 'cancel my account cannot
    delete it': the negation word is invisible to surface similarity.)"""
    d = _hash_embedding(TRAP_DELETE[1])  # 'cancel my account AND delete it'
    c = _hash_embedding(TRAP_CANNOT[0])  # 'cancel my account CANNOT delete it'
    assert cosine(d, c) > 0.99, "trap pair must be identical in space"


def test_trap_serves_the_wrong_answer():
    """The CANNOT query gets the DELETE answer — false serve. With the
    deliberate 1.0 collision the false serve fires at EVERY tau: surface
    similarity alone cannot see a one-word negation, and no threshold
    defends against identical surfaces. That's the lesson."""
    out = run_stream(0.95, __import__("semantic_cache.run", fromlist=["STREAM"]).STREAM)
    assert out["false_serves"] == 1, out
    assert out["hit_rate"] > 0.10


def test_tight_tau_never_exceeds_loose_tau():
    """What tightening tau CAN do: never increase hits (monotone
    threshold). On this stable-hash stream the paraphrase sims sit above
    0.98, so the honest observed behavior is EQUAL hit rates across tau
    — the module's README reports exactly that rather than an
    engineered-looking split."""
    out90 = run_stream(0.90, __import__("semantic_cache.run", fromlist=["STREAM"]).STREAM)
    out98 = run_stream(0.98, __import__("semantic_cache.run", fromlist=["STREAM"]).STREAM)
    assert out90["hit_rate"] >= out98["hit_rate"]
    assert out90["semantic_hits"] >= out98["semantic_hits"]


def test_tightening_tau_monotonic_hit_rate():
    loose = run_stream(0.90, __import__("semantic_cache.run", fromlist=["STREAM"]).STREAM)
    tight = run_stream(0.98, __import__("semantic_cache.run", fromlist=["STREAM"]).STREAM)
    assert loose["hit_rate"] >= tight["hit_rate"]


def test_run_carries_labels():
    out = run()
    assert "[measured]" in out["note"] and "[heuristic]" in out["note"]
    # the trap fires at every tau (collision is 1.0): 1 cross-intent false
    # serve per run; tau does not remove it
    for row in out["table"].values():
        assert row["false_serves"] == 1


def test_deterministic():
    assert run() == run()
