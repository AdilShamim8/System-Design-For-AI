# STYLING — The Writing Contract

Every layer of this course follows one contract. Read before contributing; it exists because consistency is what makes a free course feel like a product.

## Voice

- Coffee with a sharp friend, not a slide deck. Second person; active voice; no lecture tone.
- Concrete before abstract: the Friday-night spinner before "system design," Marta the librarian before "retrieval augmentation."
- Explain every term on first use in plain words; italicize it; move on. Never apologize for simplicity.

## Structure

- **One idea per paragraph** (3–5 sentences), one concept per section, sections ≥150 words or merged.
- Chapters: open with a story, end with "explain it back." Labs: open with the table (prereqs/dataset/time), end with extensions and the "what you can claim" paragraph.
- Links over duplication: if it's explained elsewhere, link it — the repo's no-duplication rule is structural, not stylistic.

## Numbers and claims

- Every number that can rot gets a date stamp ("as of late 2026"). Every incident gets its primary source. Every lab number is either *ours, from a stated run* or *yours to measure* — never folklore presented as fact.
- Arithmetic in code, not in heads (the course's own rule applies to its writing: if it's a calculation, show the script).
- "We got ≈0.75" honesty: lab results are ranges with context, because setups differ.

## Formatting

- Tables for enumerable facts (≤6 columns), prose for reasoning. No giant tables that make you scroll sideways.
- Mermaid for diagrams, inline in markdown (GitHub renders it). No ASCII-art diagrams in new content.
- Bold for the load-bearing term in a paragraph — sparingly, or it stops carrying weight.
- No "End of chapter" markers, no unrequested summaries, no filler conclusions.

## What each layer adds

- **chapters/** — Bloom's order (Remember → Understand → Apply → Analyze → Evaluate → Create) as section structure.
- **labs/** — hostile honesty: expected numbers are ranges; solutions confess mistakes; "common mistakes" sections are real ones.
- **field-notes/** — the fixed five-part anatomy (what happened / why / lessons / 30-second version / sources), always.
- **interview-prep/** — answers carry the reasoning *pattern*, never just the conclusion; every question grounds to chapters/labs.

*Adapted in spirit from the field guide's STYLING.md pattern: a short, enforceable contract beats a long style guide nobody reads.*

## The interview-layer additions (styling rules for the round-2 expansion)

The interview layer's newer files (round-2 banks, coding problems, STAR bank, process guides, drills round 2) follow three added conventions: (1) **numbers carry provenance** — every figure is either from this course's labs (name the lab) or is flagged as a rule of thumb with its origin; (2) **question IDs are stable** — Q-ML-10..14, Q-GEN-10..14, Q-AG-10..14, Q-CC-10..14, Q-BR-9..13, BQ-7..16 — cross-references elsewhere use these IDs, never renumber; (3) **the survives/collapses pattern** — behavioral and defense guidance always shows both the answer that works and the answer that fails, because the contrast is what makes the guidance usable under pressure.

## Round-5 conventions (the depth pass)

The round-5 files add two more patterns: (1) **one-pagers are self-contained** — each classic-system page must survive being read cold, with no dependency on the bridge bank (the bank links TO them, never the reverse being required); (2) **rapid-fire kernels are the unit** — answers are graded kernel-hit or kernel-miss, and the kernel line in 08b is always one sentence; (3) **mock files stay quartet-shaped** — prompt, walkthrough, curveballs, rubric, grounding — sixteen files, identical skeleton, no exceptions.

## The evidence-claims rule (2026-12-13, mission-driven extension)

The 2026-12 audit round added one enforceable rule on top of "numbers carry provenance": **every performance claim is labeled with its evidence class**, in one of exactly four tags:

1. **[measured]** — a number from a run whose config lives in a REPRO block (runtime, versions, seed, date, commit) or in `docs/audit/artifacts/`. Re-runnable by a reader.
2. **[observed]** — a pattern reported by a named public source (incident, postmortem, paper) — cite it; the citation policy in `docs/CITATIONS.md` applies.
3. **[heuristic]** — a rule of thumb the field repeats; fine to teach, always named as such ("the field's rule of thumb is…").
4. **[illustrative]** — a worked example with synthetic or assumed numbers, used for scale intuition; must be presented as "derive it like this," never as a result.

The forbidden things, explicitly: presenting [illustrative] as [measured]; implying [heuristic] is [observed]; and "production-ready," "enterprise-grade," or "scalable" as unqualified adjectives (a sentence using them must carry the evidence that licenses them — or name the missing evidence).

**Enforcement:** the content validator checks that lab `SOLUTION.md` files containing result tables carry a REPRO block (Phase 5 rollout); reviewers apply the four tags in code review for docs PRs. New chapters written after 2026-12-13 use the tags inline; legacy content adopts them opportunistically when touched, not in bulk rewrites (the no-churn rule below).

## The no-churn rule

Stable files are not rewritten to sound different. When a round touches a file, it fixes what is wrong, adds what is missing, and labels claims per the evidence rule — nothing else. Cosmetic rewrites bloat diffs, break translators' work, and hide real changes; the `git log` for a file should read as a list of *repairs and additions*, never restatements.
