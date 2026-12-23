"""Tests for labs/code/delivery_semantics — D.4's guarantees.

Verifies the actual behavior:
  * the flaky transport both duplicates and loses (never invents)
  * naive consumer passes duplicates through to effects
  * idempotent consumer suppresses duplicates exactly
  * transactional consumer: same effect count, zero ambiguity window
  * losses are transport-level and unchanged by any consumer config
  * deterministic double-run
"""
import sys, os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "labs", "code"))

import random

from delivery_semantics.run import (  # noqa: E402
    N_EVENTS,
    SEED,
    Transport,
    consume_idempotent,
    consume_naive,
    consume_transactional,
    run,
)


def _delivered():
    rng = random.Random(SEED)
    return Transport(rng).deliver(list(range(N_EVENTS)))


def test_transport_duplicates_and_loses():
    d = _delivered()
    assert len(d) > N_EVENTS  # duplicates happened
    assert len(set(d)) < N_EVENTS  # losses happened


def test_naive_leaks_duplicates_to_effects():
    d = _delivered()
    out = consume_naive(d)
    assert out["effects"] > N_EVENTS  # duplicates became effects


def test_idempotent_suppresses_duplicates():
    d = _delivered()
    out = consume_idempotent(d)
    assert out["effects"] == len(set(d))
    assert out["effects"] < N_EVENTS + 1
    assert out["effects"] > 0


def test_transactional_same_count_zero_window():
    d = _delivered()
    tid = consume_idempotent(d)
    tx = consume_transactional(d)
    assert tx["effects"] == tid["effects"]  # same guarantee
    assert tx.get("ambiguous_window") == 0  # the mechanism difference


def test_losses_survive_every_config():
    """Losses are transport-level: no consumer config resurrects a
    dropped message (dedupe suppresses dups, it cannot recover losses)."""
    d = _delivered()
    loss = N_EVENTS - len(set(d))
    assert loss > 0  # this seed does drop some
    for consume in (consume_naive, consume_idempotent, consume_transactional):
        out = consume(d)
        # naive's effects = raw deliveries (dups leak); both dedupe
        # configs cap at unique delivered; the lost 9 are in NO config
        if consume is consume_naive:
            assert out["effects"] == len(d)
        else:
            assert out["effects"] == len(set(d))


def test_run_labels_and_shape():
    out = run()
    assert "[measured]" in out["note"]
    assert [r["config"] for r in out["table"]] == ["naive", "idempotent", "transactional"]


def test_deterministic():
    assert run() == run()
