---
chapter_id: "D.1"
title: "One Key, Three Doors: Consistent Hashing and Hot Partitions"
topic: "Sharding data across machines without reshuffling the world"
track: distributed
bloom_stage: ["understand", "apply", "analyze", "evaluate"]
est_read_minutes: 22
prerequisites: ["D.0"]
teaching_goal: "Explain why naive modulo sharding reshuffles nearly every key when the cluster resizes, derive consistent hashing (with virtual nodes) as the fix, and reason about hot partitions — including the LLM-era skew that vector stores inherit from chat traffic."
primary_diagram: "diagrams/11-consistent-hashing.md"
status: stable
last_updated: 2026-12-16
---

# D.1 — One Key, Three Doors: Consistent Hashing and Hot Partitions

[D.0](D.0-three-copies-of-the-truth.md) gave you multiple copies of the *same* data. That solves durability, not size. No single machine holds a production vector index, a feature store's online tables, or a Kafka backlog that outgrew its broker — so the data must be **split across machines** (sharding/partitioning), and then a second question appears immediately: *which machine owns which key, and what happens to that ownership when machines come and go?*

*(Concept lineage: sharding is ch. 7 of* Designing Data-Intensive Applications *(2nd ed.); consistent hashing with virtual nodes comes from the Dynamo paper, DeCandia et al., SOSP 2007 — free PDF, cited in our registry. Treatment below is original.)*

## The naive answer and why it's a bomb

You have 3 nodes and a million keys. The obvious rule:

```
node = hash(key) % number_of_nodes
```

Every key lands somewhere deterministic. Reads know where to go. Done — until you add a 4th node.

With modulo, changing the modulus from 3 to 4 remaps **not one key, but almost every key**. A key stays put only if `hash % 3 == hash % 4`, which holds for roughly 1/4 of keys — meaning **~75% of your data physically moves** on a single node addition `[illustrative: exact fraction varies with key distribution]`. For a cache, that's a thundering herd of cache misses. For a vector database, that's re-shipping and re-building indexes on hundreds of gigabytes *while serving traffic*. Cluster resize goes from "routine" to "change-management incident with a migration plan," so teams avoid resizing — and then capacity planning fails instead. The bomb ticks either way.

The root cause: the mapping `key → node` depended on the **count** of nodes, so every count change rewrote the map.

## Consistent hashing: make the map depend on positions, not counts

Consistent hashing (Karger et al. 1997; productionized by Dynamo) changes the geometry:

1. Imagine a ring — a fixed, huge integer space (say `0 .. 2^64`).
2. Hash each **node** onto the ring: `hash("node-A") → position 12,019...`.
3. Hash each **key** onto the same ring.
4. A key belongs to the **first node clockwise** from its position.

```mermaid
flowchart LR
    subgraph RING["The hash ring (positions, not counts)"]
        K1["key 'user:42' → pos 40"] -->|clockwise| NA["Node A @ pos 70"]
        K2["key 'doc:9' → pos 130"] -->|clockwise| NB["Node B @ pos 150"]
        K3["key 'vid:7' → pos 230"] -->|clockwise| NC["Node C @ pos 300"]
    end
```

Now add Node D at position 100. Which keys move? Only those between position 70 and 100 — the keys whose "first clockwise node" changed from B to D. That's the *arc* D took over, nothing else. **The fraction that moves is the arc D owns, not the whole ring.** With well-spread node positions, adding one node to N moves ~**1/N** of the keys — the theoretical minimum, because the newcomer has to receive *some* data. Remove a node, and its arc simply falls to the next node clockwise. No modulus, no global remap.

```
naive modulo:   N→N+1 nodes  ⇒ ~N/(N+1) of keys move   (catastrophic)
consistent ring: N→N+1 nodes ⇒ ~1/(N+1) of keys move   (the minimum)
```

### Virtual nodes: the fix for the fix

Real systems don't put Node A at one position — they put it at **100–200 positions** ("vnodes", Dynamo's term). Why? With few nodes at one position each, ring arcs are wildly uneven: a three-node ring can easily give one node 60% of the ring by hash luck `[illustrative]`. Many small, randomly-spread positions per physical node average out the arcs, so load lands within a few percent of even. Vnodes also make rebalancing graceful: moving a * vnode* from an overloaded node to a new machine transfers a small, bounded slice instead of an unpredictable slab.

The second, quieter benefit: **failure domain spreading**. With replication from D.0, each key's N replicas go to the *next N distinct nodes* clockwise. Vnode mixing means a physical node's replicas are spread across many peers, so one machine's death distributes its load across the whole cluster instead of hammering a single "next node."

## Hot partitions: when the ring is fair and traffic still isn't

Even a perfectly balanced ring gives you balanced *storage*, not balanced *load*. Load follows the keys, and keys follow your users:

- **The celebrity partition.** One shard holds the viral account, the big enterprise tenant, the trending document. Every read for that key lands on one machine. Storage: 1% of the cluster. Traffic: 95% of the QPS. `[observed: this is the canonical pattern; exact numbers are illustrative]`
- **The time skew.** Event data hashed by timestamp bucket — "today's" partition is hot by definition, yesterday's is cold forever. Time-series stores special-case this with active/passive tiering.
- **The LLM-era skew (the one nobody had in 2010).** Vector indexes are usually partitioned by *document ID or index segment*, but queries arrive weighted by *what users ask about*. A support bot whose traffic spikes on one broken product feature hammers the partitions holding that product's embeddings. Your chat traffic's topic distribution **becomes your database's load distribution** — a feedback shape the course keeps meeting (compare the popularity spiral in [A.2](../01-ml-system-design/A.2-the-recommender-echo-chamber.md)).

**Mitigations, in the order teams usually try them:**

1. **Salting hot keys.** `big-tenant:events` becomes `big-tenant:events:{0..9}` — ten keys, ten partitions, ten times the peak capacity. Cost: reads that need *all* of the tenant's events now scatter-gather 10 partitions and merge. You've traded hot-spot throughput for read fan-out — the same trade the sharded-inverted-index makes in [B.3](../02-genai-system-design/B.3-the-librarians-competition.md).
2. **Load-aware placement.** The cluster tracks per-vnode QPS and moves hot vnodes to idle machines (vnodes make this move small — that's why they exist).
3. **Tiered caching in front of the shard.** The hot partition is hot *because* everyone asks the same question; a cache converts that repetition into hits. Works until the hot key changes — then the cache floods misses at the same shard (the thundering herd from [0.4](../00-start-here/0.4-networks-apis-and-the-request.md)'s retry-storm discussion).
4. **Admission control at the front door.** When the shard is saturated anyway, reject or queue early rather than piling latency — the bounded-queue ladder from [lab x3](../../labs/labs/cross-cutting/lab-x3/README.md) is the same mechanism pointed at shard overload.

## Where you'll meet this in the AI stack

- **Vector databases** (FAISS IVF's `nlist`, Milvus, Vespa, pgvector with declarative sharding): the IVF clusters you met in [lab a5](../../labs/labs/track-a/lab-a5/README.md) are shards in miniature — and the `nprobe` setting is a per-query *scatter-gather fan-out* decision, the same trade as salting.
- **Kafka partitions.** A topic's partitions are a ring (Kafka uses keyed assignment rather than hashing, but the hot-key problem is identical: one `customer_id` key → one partition → one consumer's queue grows unboundedly while others idle).
- **Feature stores.** Entity keys (`user_id`) shard the online store. The whale users — the ones your business cares most about — are precisely the skewed keys. Salt or accept their partition sizing.
- **Agent scratch state.** C.7's durable checkpoints shard by `episode_id`. One long-running, tool-heavy episode is a hot key; state stores cap per-episode size and spill to blob storage — a per-key TTL/size limit, not a ring problem, but the same "one key, all the traffic" shape.

## The five questions this chapter should have planted

1. What rule maps my keys to my machines — and does that rule depend on the *count* of machines? (If yes, resizes are migrations.)
2. When I add a node, what fraction of data moves, and who told me so? (~1/N for a ring with vnodes; measure it — that's [lab d1](../../labs/labs/track-d/lab-d1/README.md)'s core assertion.)
3. Are my vnodes spread enough that storage is even? (Check the min/max vnode arc spread, not the average.)
4. What's my hottest key right now, and which partition holds it? (If you can't answer from a dashboard, the first outage will answer it for you.)
5. When that key gets 100× hotter, which mitigation fires first — salt, move, cache, or reject — and who decided?

---

**DO** — build it: [Lab d1](../../labs/labs/track-d/lab-d1/README.md) builds `distkv`, a ring-sharded key-value store with vnodes; you'll measure the ~1/N remap claim yourself and break it with a hot key.

**PERFORM** — say it out loud: "We ring-hash with 150 vnodes per node, so a resize moves ~1/N of keys and the hottest arc is bounded by vnode size. Our hottest key is tenant 881; at 10× its current QPS the plan is salting to 16 sub-keys and accepting the read fan-out."

**REVIEW** — flashcards [Distributed Systems](../../interview-prep/flashcards/11-distributed-systems.md); the hot-partition playground sim lets you feel the skew curve before you can recite it.
