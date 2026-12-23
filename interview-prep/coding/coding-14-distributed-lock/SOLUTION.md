# Coding 14 — Worked Solution

*(Attempt the problem first. The value is the delta between your
answer and this one.)*

The screen's real question is *where the defense lives*. The code is
short; the locus of the fix is the answer.

**The diagnosis.** A TTL lease is a bet, not a guarantee: the lock
service grants exclusivity *for the TTL window only*. When A stalls
past TTL, the service's re-grant to B at TTL is *correct behavior* —
the service cannot know A stalled (that's the whole distributed-systems
problem: it cannot distinguish a slow holder from a dead one without
becoming a heartbeats subsystem). The corruption needs no bug: valid
lease, valid grant, two writers. The incident logs said "both pods
held the lock" — they did; the lock didn't lie, the *expiry model*
lied about what "held" means past TTL.

```python
class LeaseLock:
    def __init__(self):
        self.holder, self.expires, self.fence = None, 0, 0
    def acquire(self, node, now):
        if self.holder is None or now >= self.expires:
            self.fence += 1                    # monotonic token
            self.holder, self.expires = node, now + TTL
            return self.fence
        return None
    def release(self, node, now):
        if self.holder == node and now < self.expires:
            self.holder = None
            return True
        return False

class FencedStore:
    def __init__(self):
        self.last_token, self.committed = 0, []
    def write(self, token, value):
        if token < self.last_token:            # THE check
            return False                        # stale claim rejected
        self.last_token = token
        self.committed.append((token, value))
        return True
```

**The scenario drive** (the part most candidates skip): B writes
first (prompt acquirer), A writes late (stalled holder). Unfenced: 4
double-writes commit — including 2 under a stale claim, corruption with
a valid-looking paper trail. Fenced: 2 commit, **2 blocked** at the
store. The reference module (`labs/code/distributed_lock`, seed
20261223) produces exactly these counts.

**Why fencing is the answer** (and why "increase the TTL" isn't): a
longer TTL shrinks the window but also blocks recovery when a holder
*actually* dies — you trade availability for a smaller corruption
window, forever, without eliminating it. The fencing token moves the
defense to the only place that *knows* the ordering: the resource
being written. The lock becomes a hint; the token is the contract.

**The test question** (the differentiator): assert that stale tokens
are rejected and fresh tokens commit (the store's unit semantics);
assert the *count* of blocked writes equals the split-brain count;
assert determinism. What you *cannot* assert: that split-brain stops
happening — it doesn't; the incident class changes from "corruption"
to "blocked write" (observable, alertable, retryable). Say that
sentence in the interview; it's the difference between fixing the
mechanism and understanding the system.

## Rubric (grade yourself, 1-5 each)

| Dimension | 1 (miss) | 3 (kernel) | 5 (senior) |
|---|---|---|---|
| Diagnosis | "Redis bug" | TTL expiry + re-grant mechanism | the service *cannot* distinguish slow from dead; the model lies, not the lock |
| Implementation | lock without tokens | tokens + fenced store | monotonicity pinned by test; store rejects only stale |
| Measurement | "it works" | committed vs blocked counted | the 4/2 table with split-brain count; unfenced corruption named |
| The fix's locus | longer TTL | fencing tokens | explains why TTL-tuning is a trade with the wrong axis |
| Testing | happy path | stale-token unit test | states what's untestable (the window persists; only the damage moves) |

**Grounding:** lab [d2](../../../labs/track-d/lab-d2/README.md) · chapter [D.4](../../../chapters/06-distributed-systems/D.4-the-log-that-never-forgets.md) · `labs/code/distributed_lock` (8 tests) · Q-BR-8 · the [distributed_lock experiment notes](../../../labs/code/distributed_lock/README.md)
