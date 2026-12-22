# Coding 13 — Worked Solution

*(Attempt the problem first. The value is the delta between your answer
and this one.)*

The screen's real question is *which artifact you accept and who pays*.
The code is 40 lines; the policy is the answer.

```python
class FixedWindow:
    """Cheap; boundary artifact: 2x rate at window edges."""
    def __init__(self, rate):
        self.rate, self.w, self.n = rate, -1, 0
    def allow(self, t):
        w = int(t)
        if w != self.w:
            self.w, self.n = w, 0
        if self.n < self.rate:
            self.n += 1
            return True
        return False

class TokenBucket:
    """Smooth; bursts up to capacity by DESIGN."""
    def __init__(self, rate, capacity=None):
        self.rate = rate
        self.cap = capacity if capacity is not None else rate
        self.tokens, self.last = float(self.cap), 0.0
    def allow(self, t):
        self.tokens = min(self.cap, self.tokens + (t - self.last) * self.rate)
        self.last = t
        if self.tokens >= 1:
            self.tokens -= 1
            return True
        return False

class SlidingWindow:
    """Two-window approximation: the log's fairness, O(1) memory."""
    def __init__(self, rate):
        self.rate, self.prev, self.cur, self.w = rate, 0, 0, -1
    def allow(self, t):
        w = int(t)
        if w != self.w:
            self.prev, self.cur = (self.cur if w - self.w == 1 else 0), 0
            self.w = w
        if self.prev * (1.0 - (t - w)) + self.cur < self.rate:
            self.cur += 1
            return True
        return False
```

**The measurements you should have produced** (seeded burst: 10 requests
at t=0.95, rate 5/s — from `labs/code/rate_limiter`, the REPRO):

| Algorithm | Edge admissions | Behavior |
|---|---:|---|
| FixedWindow | **10** (2× the rate) | each window independently allows 5 — the straddling burst gets both |
| TokenBucket | 5 | capacity bounded; refills at the steady rate — *intended* burst tolerance |
| SlidingWindow | ~5-6 | within 1 of the exact log's answer at O(1) memory |

**The storm answer (the part most candidates miss).** Backoff without
jitter does not de-synchronize anything: every client's 1-2-4-8 ladder
aligns, so when the dependency recovers, the whole herd hits it in the
same slot — the measured recovery-slot load in
`labs/code/timeout_retry` is 40 of 40 clients with aligned backoff vs
9 of 40 with full jitter (uniform-in-[0,2^k] delays). The fix is jitter,
not more backoff; the cost is tail latency (last client slot 15 vs 3).
That's why the storm survived the limiter: the limiter gates *rate*,
not *phase*.

**What ships where.** The API gets the **token bucket** (or sliding
window when exactness matters): legitimate bursts are the *intended*
behavior at the front door — a customer's page-load fan-out shouldn't
429. The internal retry path gets **backoff + full jitter** and a
**circuit breaker** (see `labs/code/circuit_breaker`: 20 user-visible
failures cut to 6 with 28 fast refusals): retries are *our* traffic, so
we control the phase, and a breaker isolates the dependency instead of
taxing it.

## Rubric (grade yourself, 1-5 each)

| Dimension | 1 (miss) | 3 (kernel) | 5 (senior) |
|---|---|---|---|
| Fixed window + artifact | implements; no artifact measured | measures the 2× edge | explains *why* (windows independent) |
| Token bucket | correct refill | measures capacity-bounded edge | names burst tolerance as the design goal, not a bug |
| Sliding window | two-window attempt | within ~1 of exact | states the O(1)-memory trade and when exactness is worth the log |
| Storm question | "add jitter" | jitter + phase explanation | cites the 40-vs-9 recovery-slot table and the tail-latency cost |
| Shipping choice | one algorithm everywhere | per-surface choice | justifies by whose traffic it is + breaker for the dependency |

**Grounding:** chapter [0.4](../../../chapters/00-start-here/0.4-networks-apis-and-the-request.md) · [X.5](../../../chapters/04-cross-cutting/X.5-when-production-breaks.md) · labs [x2](../../../labs/cross-cutting/lab-x2/README.md) · `labs/code/rate_limiter` (8 tests) · `labs/code/timeout_retry` (8 tests) · `labs/code/circuit_breaker` (9 tests) · Q-BR-4 · Q-CC-11/12
