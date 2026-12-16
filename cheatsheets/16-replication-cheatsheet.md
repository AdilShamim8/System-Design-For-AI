# 16 — Replication, Quorums & Consistency (Track D in one page)

## The dial (N=3 shown)

| Config | You get | You pay | Use when |
|---|---|---|---|
| W=1 async | fast acks | data loss on failover | disposable cache |
| R=1, W=N | fresh fast reads | dead replica halts writes | read-heavy, tiny writes |
| **R=2, W=2** | fresh + survives 1 failure | +1 RTT each way | the default answer |
| R=N, W=1 | durable writes | dead replica halts reads | rare |

**The inequality:** R + W > N ⇒ read group ∩ write group ≠ ∅ ⇒ last-acked write is visible. Memorize it; it's half of bank 07.

## Consistent hashing

- Key → first vnode clockwise on a 2^64 ring. Add a node ⇒ moves only its arc: **~1/N** (vs ~75% for modulo at 3→4).
- Vnodes (100–200/node): even share + bounded rebalance slices + failure spreading.
- Replicas: next N distinct nodes clockwise.
- Hot key exits, in order: **cache → salt (k sub-keys, k-way read fan-out) → move vnode → reject**.

## 2PC vs saga (the one-table answer)

| | 2PC | Saga |
|---|---|---|
| Guarantee | atomic, all-or-nothing | eventual, compensated |
| Weakness | coordinator death blocks (locks held) | visible partial states |
| Pick when | one DC, you own all stores | external APIs, human steps, minutes-long steps (an LLM call IS one) |

## Raft (the five sentences)

1. Randomized election timeouts (150–300 ms); timeout → candidate, term++, RequestVote.
2. Majority vote ⇒ leader; two majorities must overlap ⇒ one leader per term, ever.
3. Higher term always wins; a deposed leader steps down on sight.
4. Commit on majority; committed entries survive every election (overlap again).
5. Log matching: identical prefix up to any shared (index, term); stray uncommitted entries get overwritten.

## Exactly-once effect

- Delivery: at-least-once (impossible to do better across a crash).
- Effect: exactly-once, IF (a) producer idempotent, (b) offsets transactional in-log, (c) external effects dedupe on event ID in the same local transaction as the effect.

## The interview one-liners

- "N=3, W=2, R=2: writes survive one loss, reads fresh after ack; two losses refuse — by design."
- "Adding a node to my ring moves ~1/N of keys; I measured __% on 400 keys."
- "Exactly-once delivery is impossible; exactly-once effect costs one dedupe lookup."
- "My freshness budget = consumer lag + replica lag; both are on my dashboard."

Cross-links: D.0–D.4 · lab d1/d2 · diagram 10–13 · bank 07 (Q-DS-*) · deck 11.
