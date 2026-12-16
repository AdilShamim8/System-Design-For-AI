# Lab d2 — The N=3 Store and the Two-Stage Pipeline: Quorums and Exactly-Once, Measured

| | |
|---|---|
| **Prerequisites** | Chapters D.0, D.4 (replication, streams) · Lab d1 (the ring) |
| **You will build** | A three-replica store with tunable R/W where you *measure* the stale-read rate — then a two-stage log pipeline with a crash-injecting consumer where you *measure* the duplicate-effect rate, with and without dedupe |
| **Est. time** | 2.5 hours |
| **Cost** | $0 (offline, deterministic) |
| **Dataset** | Synthetic events (built in); no download |

**The story.** D.0 told you R+W>N makes reads fresh. That's a *theorem* — and theorems are cheap to recite. In this lab you run the experiment that makes it yours: a store where you can dial R and W independently, a writer, a reader, and a counter that ticks every time a read serves something older than the last acknowledged write. Then you flip to D.4's world: a pipeline whose consumer *will* be killed mid-process, and the question that separates engineers who've run production from everyone else — "what happens twice?"

## Part 1 — The stale-read experiment (60 min)

Build on lab d1's `DistKV` (or import `labs.code.distkv`):

```python
class Experiment:
    def __init__(self, R, W):
        self.kv = DistKV(["a", "b", "c"], replicas=3, read_quorum=R, write_quorum=W)

    def trial(self, n=200):
        stale = 0
        for i in range(n):
            self.kv.put("x", f"v{i}")                 # the acknowledged write
            got = self.kv.get("x", quorum=self.kv.R)  # the read that must see it
            if got != f"v{i}":
                stale += 1
        return stale / n
```

**Run the matrix** (the number to write in your STAR bank):

| Config | R+W vs N | Expected stale rate | Your measured rate |
|---|---|---|---|
| R=1, W=1 | 2 < 3 | > 0 (freshness NOT guaranteed) | ___ |
| R=1, W=3 | 4 > 3 | 0 (fresh, but a dead replica halts writes) | ___ |
| R=3, W=1 | 4 > 3 | 0 (fresh, but a dead replica halts reads) | ___ |
| R=2, W=2 | 4 > 3 | 0 (the workhorse) | ___ |

To make R=1,W=1 actually fail, inject replica lag: after each write, crash the newest-value holder and restart it stale (d1's drill 3 gives you the mechanics). The point of the experiment is to *watch the dial turn*: the same store, four settings, four freshness/availability points.

**The interview line this lab earns you:** "With N=3 I measured stale reads at __% at R=1 and 0% at R=2 — the cost of R=2 was +__ms p50 on my laptop, which is the same trade production pays across a real network."

## Part 2 — The two-stage pipeline (60 min)

Now D.4's world. A log (a list), a producer, and a consumer that must do two things atomically: process the event and advance its offset. **It can't** — and that's the lab:

```python
log = [{"id": i, "payload": f"doc-{i}"} for i in range(50)]
effects = []          # the "index" the consumer writes
offset = 0

def consume(crash_at):
    global offset
    for i, evt in enumerate(log[offset:], start=offset):
        effects.append(evt["payload"])     # (1) the effect
        if i == crash_at:
            return "CRASHED BEFORE OFFSET COMMIT"   # (2) never happened
        offset = i + 1                     # (2) the offset commit
    return "done"
```

**Checkpoint 1:** run `consume(crash_at=10)`, then `consume(crash_at=-1)` (restart). Count `len(effects)` vs `len(log)`: **11 documents are in the index twice.** You have just demonstrated, in your own terminal, why exactly-once *delivery* is impossible: the crash landed between (1) and (2), and no ordering of the two survives a crash between them.

## Part 3 — The fix: exactly-once *effect* (45 min)

Add the dedupe table — the effect and the event ID commit together, atomically, in one local transaction (here: one append to one dict, which Python makes atomic by the GIL; in production, one database transaction):

```python
seen = {}                                     # event_id -> payload (the dedupe table)

def consume_deduped(crash_at):
    global offset
    for i, evt in enumerate(log[offset:], start=offset):
        if evt["id"] not in seen:             # dedupe BEFORE the effect
            effects.append(evt["payload"])
            seen[evt["id"]] = True            # effect + mark, together
        if i == crash_at:
            return "CRASHED"
        offset = i + 1
    return "done"
```

**Checkpoint 2:** same crash, same restart. `len(effects) == 50` — no duplicates, offsets replayed harmlessly. The delivery was still at-least-once; the *effect* became exactly-once because you built the dedupe key.

**The failure injection matrix** (run all four, record the duplicate counts):

| Scenario | Duplicates without dedupe | With dedupe |
|---|---|---|
| crash before effect | 0 | 0 |
| crash between effect and offset | __ | __ |
| crash after offset commit, before "done" | __ | __ |
| double-delivery of one event (producer retry) | __ | __ |

## Part 4 — The freshness budget (15 min, stretch)

Wire the two halves: the pipeline's last stage writes to your N=3 store. A read endpoint answers "is doc X indexed?" Now vary consumer lag (sleep one stage) and watch the endpoint's staleness = consumer lag + read freshness. This is case study 09's freshness SLO decomposed into the two numbers you now know how to measure.

## What you must be able to say afterward

1. "R+W>N is a freshness theorem; I measured __% stale at R=1 and 0% at R=2 on N=3, and the latency delta was __."
2. "Exactly-once delivery is impossible because the effect and the offset commit cannot be atomic across a crash; exactly-once *effect* costs one dedupe-table lookup per event, which I measured at __% duplicate-rate reduction."
3. "My pipeline's freshness budget is consumer lag + read quorum; both are on my dashboard."

## Failure injection checklist

- [ ] R=1 stale-read rate measured
- [ ] crash-between-effect-and-offset duplicate observed
- [ ] dedupe table kills the duplicates (same crash)
- [ ] producer retry duplicates handled by the same key
- [ ] freshness budget decomposed and measured

## System-design question

Your RAG ingestion pipeline "lost" a document last night: the user sees it in the source system but search returns nothing. Using today's machinery, list every place between `upload` and `query` where the document could have been dropped or duplicated — and for each, name the mechanism that detects it (offset lag? dead-letter? dedupe table? quorum refusal?).

---

**SOLUTION:** the reference `labs/code/distkv/run.py` carries Part 1's machinery (`stats["stale_reads"]` counts exactly the R=1 failures); Part 2–3 are 30 lines on the pattern above — the *invariants* are in `tests/test_distkv.py` (quorum refusal, read repair).
