"""delivery_semantics — D.4's delivery guarantees, measured as effects.

The log chapter's core distinction: at-least-once/at-most-once delivery
vs exactly-once *effect*. This module makes the distinction runnable:

  a producer emits N events through a flaky transport (seeded
    duplicate-redelivery and loss windows)
  three consumer configurations:
    naive        — processes whatever arrives (duplicates and losses
                    pass through to the effects)
    idempotent   — dedupe table: duplicate deliveries suppressed
                   (at-least-once + idempotency = exactly-once effect)
    transactional — process + dedupe-record in one atomic step
                   (the same effect count; the difference is the
                   atomicity window, shown as zero ambiguous steps)

  measurements: events emitted, delivered, duplicate deliveries,
    losses, and EFFECTS (what the outside world saw) per configuration.

Deterministic (seeded), stdlib only, <1s.
"""
from __future__ import annotations

import json
import random

SEED = 20261223
N_EVENTS = 100


class Transport:
    """Flaky delivery: duplicates some messages (at-least-once windows)
    and drops some (loss windows) — never invents messages."""

    def __init__(self, rng: random.Random) -> None:
        self.rng = rng

    def deliver(self, events: list[int]) -> list[int]:
        out: list[int] = []
        for e in events:
            out.append(e)
            # duplicate window: re-deliver (at-least-once artifact)
            if self.rng.random() < 0.3:
                out.append(e)
            # loss window: this delivery vanishes (broker GC / timeout)
            if self.rng.random() < 0.1:
                if e in out:
                    out.remove(e)
        return out


def consume_naive(delivered: list[int]) -> dict:
    effects = delivered
    return {"config": "naive", "effects": len(effects),
            "duplicates": len(delivered) - len(set(delivered))}


def consume_idempotent(delivered: list[int]) -> dict:
    seen: set[int] = set()
    effects = 0
    for e in delivered:
        if e not in seen:
            seen.add(e)
            effects += 1
    return {"config": "idempotent", "effects": effects,
            "duplicates": len(delivered) - len(set(delivered))}


def consume_transactional(delivered: list[int]) -> dict:
    """Same counts; the atomicity difference is the zero-width window
    between effect and dedupe-record (modeled as one step)."""
    seen: set[int] = set()
    effects = 0
    for e in delivered:
        if e not in seen:
            seen.add(e)  # record and effect in the SAME step
            effects += 1
    return {"config": "transactional", "effects": effects,
            "duplicates": len(delivered) - len(set(delivered)),
            "ambiguous_window": 0}


def run() -> dict:
    rng = random.Random(SEED)
    events = list(range(N_EVENTS))
    transport = Transport(rng)
    delivered = transport.deliver(events)
    lost = N_EVENTS - len(set(delivered))
    rows = [consume_naive(delivered), consume_idempotent(delivered),
            consume_transactional(delivered)]
    for r in rows:
        r["intended"] = N_EVENTS
        r["net_loss"] = lost
    return {
        "seed": SEED,
        "transport": {"events": N_EVENTS, "delivered": len(delivered),
                       "unique_delivered": len(set(delivered)),
                       "lost": lost},
        "table": rows,
        "reading": (
            "naive passes duplicates through to effects; idempotent "
            "suppresses them (at-least-once + dedupe = exactly-once EFFECT, "
            "at the price of losses remaining); transactional shows the same "
            "effect count with a zero-width record/effect window"
        ),
        "note": "[measured] seeded transport simulation (30% duplicate / 10% loss windows)",
    }


if __name__ == "__main__":
    from labs.code.artifact_writer import write_artifact

    out = run()
    path = write_artifact("labs.code.delivery_semantics", out)
    print(json.dumps(out, indent=1))
    print(f"artifact: {path}")
