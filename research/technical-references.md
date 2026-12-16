# Technical References — the course's verified source system

This file governs what the course cites and how. It extends `docs/CITATIONS.md` (which covers incident and benchmark sources) with the engineering-reference layer added in the round-6 research upgrade. Full book provenance (TOCs, licenses, verification dates) lives in `research/source-registry.yaml`.

## How references are used here

1. **Concepts, not content.** A reference marks the lineage of an idea (e.g., quorum reads trace to Dynamo/RQW and DDIA's replication chapter). The explanation, example, diagram, and code in this repository are original.
2. **Verifiable or not cited.** Every reference below was opened or cross-verified on 2026-12-16. If we could not verify it, it says so.
3. **Free over paid.** Where a free primary source exists (papers, docs, engineering posts), we cite it alongside the book. Learners never need to buy anything.

## Books (further reading — optional)

| Book | Authors | Ed. | Cited in our chapters | Free primary sources for the same ideas |
|---|---|---|---|---|
| Designing Data-Intensive Applications | M. Kleppmann, C. Riccomini | 2nd, 2026 | D.0–D.4 (lineage) | Dynamo paper; Raft paper; Kafka docs (below) |
| Designing Machine Learning Systems | C. Huyen | 1st, 2022 | A.8 (lineage) | Google's "Machine Learning: The High Interest Credit Card" (Sculley et al., 2014); our lab a7 |
| LLM Engineer's Handbook | P. Iusztin, M. Labonne (Packt) | 1st, 2024 | S.5 (architecture shape) | the repo's own labs/code/ end-to-end pipeline |
| AI Engineering | C. Huyen | 1st, 2025 | B.9 framing, S.5 | BPE paper (below); our lab b1 |
| Agentic Reliability Engineering | D. Jámbor | 1st, 2026 | C.7 (lineage) | Temporal's durable-execution docs (below); our lab c6 |

None of these books is required. Each of our chapters stands alone, and points to a free primary source for deeper reading.

## Primary sources (free, verifiable)

| Source | What it grounds | Where used |
|---|---|---|
| Ongaro & Ousterhout, *In Search of an Understandable Consensus Algorithm* (raft.github.io/raft.pdf) | Raft terms: leader, term, log replication, election timeout | D.3, diagram 13 |
| DeCandia et al., *Dynamo: Amazon's Highly Available Key-value Store* (SOSP 2007) | Consistent hashing with virtual nodes; quorum R/W; hinted handoff | D.0, D.1, diagram 11, labs d1/d2 |
| Confluent, *Exactly-once Semantics in Apache Kafka* (blog) | Idempotent producer; transactional consumer; "exactly-once is end-to-end" | D.4 |
| Sennrich et al., *Neural Machine Translation of Rare Words with Subword Units* (2016) | BPE for tokenization | B.9 |
| Temporal.io docs, *Durable Execution* concept pages | Event-sourced workflow state; replay-on-recovery | C.7, lab c6 |
| Pat Helland, *Immutability Changes Everything* (CIDR 2015) | Append-only logs as the backbone of event pipelines | D.4, S.5 |

## Citation rules for contributors (extends `docs/CITATIONS.md`)

1. Performance claims keep the four evidence tags (`[measured]`, `[observed]`, `[heuristic]`, `[illustrative]`); `[measured]` requires a REPRO block or artifact.
2. Never cite a book chapter page number (we do not have verified page access). Cite chapter titles, which are in `research/source-registry.yaml`.
3. Never attribute a concept to a book without a row in `source-registry.yaml` saying so.
4. When a free primary source exists, cite it first; the book is the deeper dive.
