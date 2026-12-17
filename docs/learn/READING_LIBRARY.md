# The Engineering Reading Library

What to read after (or alongside) the course — and what each thing is *for*. Three honesty rules govern this page: (1) **the course is self-contained** — nothing here is required; (2) the five professional books are **concept lineages, never sources we copied** (see `research/source-registry.yaml` for exactly what was reviewed); (3) **free beats paid** — every book below has its free primary-source companions listed first.

## The five professional books (optional further reading)

| Book | Why it's worth your money | Read it after | Prereqs |
|---|---|---|---|
| **Designing Data-Intensive Applications**, 2nd ed. — Kleppmann & Riccomini (O'Reilly, 2026) | The deepest single treatment of replication, partitioning, transactions, consensus, and stream processing — the substrate Track D teaches by building | Track D (D.0–D.4) | Comfortable with the course's Module 0 + curiosity |
| **Designing Machine Learning Systems** — C. Huyen (O'Reilly, 2022) | The ML-lifecycle canon: data engineering, leakage, drift, deployment, continual learning — the "why" behind Track A's labs | Track A | Python + basic ML vocabulary |
| **LLM Engineer's Handbook** — Iusztin & Labonne (Packt, 2024) | An end-to-end LLM system built chapter by chapter (data → RAG → fine-tuning → serving → LLMOps); closest in spirit to our S.5 capstone | Labs b2–b6, then S.5 | Track B basics; the companion repo is MIT |
| **AI Engineering** — C. Huyen (O'Reilly, 2025) | Foundation-model engineering as a discipline: evaluation methodology, prompt/RAG/finetuning decisions, inference optimization, dataset engineering | Track B + B.9 | Track B basics |
| **Agentic Reliability Engineering** — D. Jámbor (O'Reilly, 2026) | Agent reliability as an operations discipline: incident response, governed autonomy, chaos for agents — the ideas lab c7 implements as a 150-line drill | Lab c6, c7 | Track C |

**If you buy only one:** the one whose layer you work in daily. **If you buy none:** the free sources below teach the same core ideas.

## Free primary sources (the papers the books stand on)

| Source | Teaches | Pairs with |
|---|---|---|
| [Raft — In Search of an Understandable Consensus Algorithm](https://raft.github.io/raft.pdf) (Ongaro & Ousterhout) | Leader election, terms, log replication — readable, with diagrams | D.3, diagram 13, lab d1 |
| [Dynamo](https://www.allthingsdistributed.com/files/amazon-dynamo-sosp-2007.pdf) (DeCandia et al., SOSP 2007) | Consistent hashing + vnodes, quorum R/W, hinted handoff — production thinking in 14 pages | D.0, D.1, labs d1/d2 |
| [Consistent Hashing and Random Trees](https://www.akamai.com/site/ko/documents/research-paper/consistent-hashing-and-random-trees-distributed-caching-protocols-for-relieving-hot-spots-on-the-world-wide-web-e.pdf) (Karger et al., 1997) | The original ring | D.1 |
| [Neural Machine Translation of Rare Words with Subword Units](https://arxiv.org/abs/1508.07909) (Sennrich et al., 2016) | BPE, the algorithm under every tokenizer | B.9, tokenizer module |
| [Immutability Changes Everything](https://www.cidrdb.org/cidr2015/Papers/CIDR15_Paper16.pdf) (Helland, CIDR 2015) | Why append-only logs win | D.4, S.5 |
| [Exactly-once Semantics in Apache Kafka](https://www.confluent.io/blog/exactly-once-semantics-are-here-are-they-here/) (Confluent) | Idempotent producers + transactional offsets, plainly | D.4, lab d2 |
| [Hidden Technical Debt in Machine Learning Systems](https://proceedings.neurips.cc/paper/2015/file/86df7dcfd896fafa2b7b8e73fe679fbb-Paper.pdf) (Sculley et al., 2015) | Why the model is the small box in the big system | A.0, X.0 |
| [Attention Is All You Need](https://arxiv.org/abs/1706.03762) (Vaswani et al., 2017) | The transformer, from the source | B.0–B.2 |
| Temporal's [Durable Execution](https://docs.temporal.io/develop/python/durable-execution) docs | Event-sourced workflow state, replay-on-recovery | C.7, lab c6 |

## Official documentation worth bookmarking

- **[pgvector](https://github.com/pgvector/pgvector)** and **[FAISS](https://github.com/facebookresearch/faiss/wiki)** — the two vector indexes our labs measure (a5).
- **[Kafka concepts](https://kafka.apache.org/documentation/#fundamentals)** — logs, partitions, consumer groups, said plainly.
- **[SRE Book](https://sre.google/sre-book/table-of-contents/)** (free online) — SLOs, alerting, post-mortems; the vocabulary of X.3.
- **[MCP specification](https://modelcontextprotocol.io/)** — tool protocols, from the source (C.6b).

## Datasets used in the labs (licenses verified per lab)

Each lab's `DATA.md` documents provenance and license: MovieLens (GroupLens, free with attribution), NYC Taxi (NYC Open Data), SQuAD (CC BY-SA 4.0), SEC EDGAR (US public records), plus our seeded synthetic fixtures (MIT, with the repo).

## Access honesty

The maintainer's O'Reilly subscription covers *the maintainer*. This repository used only public catalogs, TOCs, publisher metadata, and openly licensed companion repos (see `docs/research/SOURCE_REGISTER.md` for the entry-by-entry record). Nothing behind a paywall was extracted, and no book content is reproduced here — the course stands on its own explanations, and points you to the books when you want the deep dive.
