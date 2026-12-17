# Source Register — what we consulted, how, and what we could not access

**Verification date:** 2026-12-17 · **Protocol:** public catalog pages, publisher metadata, author sites, and companion repos only. No authenticated extraction, no bulk download, no paywall bypass. Each entry records what was *actually* reviewed.

## The five books (further reading — none required, none copied)

| # | Book | Edition / status | What we actually reviewed | Access limits |
|---|---|---|---|---|
| 1 | **Designing Data-Intensive Applications** — Kleppmann **& Riccomini** (O'Reilly) | 2nd ed., published 2026-03; 14 chapters | Public catalog TOC (all 14 chapter titles), dataintensive.net, companion repo `ept/ddia-references` (CC BY-NC 4.0, tracks 1st ed.) | Full text NOT reviewed. Chapter prose, figures, exercises unseen. |
| 2 | **Designing Machine Learning Systems** — Chip Huyen (O'Reilly) | 1st ed., 2022-05; 11 chapters | Public TOC; companion repo `chiphuyen/dmls-book` — **no license** (all rights reserved), used only to confirm TOC | Full text NOT reviewed; repo content not reused. |
| 3 | **LLM Engineer's Handbook** — **Iusztin & Labonne** (Packt, on O'Reilly's platform) | 1st ed., 2024-10; 11 chapters + appendix | Public TOC; Packt's official preview PDF; companion repo `PacktPublishing/LLM-Engineers-Handbook` (**MIT** — license verified; architecture ideas studied, no code copied) | Full text NOT reviewed. |
| 4 | **Agentic Reliability Engineering** — Dávid Jámbor (O'Reilly) | Final e-release 2026-12; print 2027-01; 15 chapters in 4 parts | Public catalog TOC (all 15 titles + 4 part titles); product ID `0642572294809` verified as an O'Reilly ID, **not** an ISBN | Full text NOT reviewed. **No companion repo exists** (verified). |
| 5 | **AI Engineering** — Chip Huyen (O'Reilly) | 1st ed., 2025-01; 10 chapters | Public TOC (cross-checked against the author's ToC.md in `chiphuyen/aie-book` — repo itself **has no license**; used only to confirm TOC) | Full text NOT reviewed. |

**Integrity statement.** We never claim to have read any of these books. They serve as *concept lineages*: the engineering principles (quorums, consistent hashing, drift taxonomies, durable execution) are public, decades-old, and verified against open primary sources. Every explanation, diagram, example, exercise, and line of code in this repository is original.

## Open primary sources (free, verified, cited in lessons)

| Source | Supports | Used in |
|---|---|---|
| Ongaro & Ousterhout, *Raft* (raft.github.io/raft.pdf) | Leader election, terms, log matching | D.3, diagram 13, lab d1 |
| DeCandia et al., *Dynamo* (SOSP 2007) | Consistent hashing + vnodes, quorum R/W, hinted handoff | D.0/D.1, labs d1/d2 |
| Karger et al., *Consistent Hashing* (1997) | The ring itself | D.1 |
| Sennrich et al., *Subword Units* (2016) | BPE | B.9, tokenizer module |
| Helland, *Immutability Changes Everything* (CIDR 2015) | Log-based pipelines | D.4, S.5 |
| Confluent, *Exactly-once in Kafka* | Idempotent producers, transactional offsets | D.4, lab d2 |
| Temporal.io durable-execution docs | Event-sourced workflow state | C.7, lab c6 |
| Sculley et al., *Hidden Technical Debt in ML Systems* (2014) | ML-systems glue cost | A.0 lineage |
| J. Gray & L. Lamport (consensus/2PC literature) | 2PC blocking window | D.2 |

## Structural references (repos studied for information architecture only — no content copied)

system-design-primer, build-your-own-x, developer-roadmap, ossu/computer-science, mlops-zoomcamp, ai-agents-for-beginners, machine-learning-systems-design, free-programming-books, roadmap.sh, huggingface.co/learn. Principles adapted originally: roadmap-first entry points, "build it yourself" lab spine, self-contained progression with prerequisites, verified counts over badges. No branding, text, or assets reused.

## Datasets (licenses checked in labs' DATA.md)

MovieLens (GroupLens — free, attribution), NYC Taxi (NYC Open Data), SQuAD (CC BY-SA 4.0), SEC EDGAR (US public records), synthetic fixtures (ours, MIT with the repo).
