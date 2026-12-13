# Contributing

First: thank you. This project exists because free, beginner-first, storytelling-taught AI system design content should exist.

---

## The contract

Every chapter obeys the pedagogy contract:

1. **Bloom's Taxonomy in order** — Remember → Understand → Apply → Analyze → Evaluate → Create
2. **Open with a story**, not a definition
3. **One idea per paragraph, one analogy per concept, plain words over jargon**
4. **No lecture voice** — coffee with a sharp friend
5. **Never assume unstated prerequisites** — link inline
6. **End with "explain it back"** — not a multiple-choice quiz
7. **Cite real sources** — papers, engineering blogs, official docs
8. **Date-stamp time-sensitive claims**

The quality bar: a reader with zero prior exposure can follow start to finish without opening another tab; every technical claim survives a staff AI engineer's fact-check; it reads aloud without sounding like documentation.

---

## Ways to contribute

1. **Fix a typo or error** — open a PR
2. **Improve a diagram** — edit the Mermaid `.mmd` source
3. **Write a missing chapter** — check ROADMAP, open an issue to claim it
4. **Add a question** — scenario-framed, with worked answer
5. **Improve the website** — fix bugs, add features, improve design

---

## Technical conventions

- **Chapters**: `chapters/{track-dir}/{chapter_id}-{slug}.md`
- **Frontmatter**: `chapter_id`, `title`, `topic`, `track`, `bloom_stage`, `est_read_minutes`, `prerequisites`, `teaching_goal`, `status`, `last_updated`
- **Diagrams**: Mermaid in fenced code blocks (GitHub renders natively)
- **Citations**: inline Markdown links to primary sources
- **Website**: Next.js 16, TypeScript, Tailwind CSS, shadcn/ui

---

## Review process

1. **Small fixes**: reviewed within a few days
2. **New chapters**: reviewed against the pedagogy contract. Expect at least one round of feedback.
3. **Website changes**: reviewed for functionality, design, and mobile responsiveness

All contributions are MIT-licensed.

See [CODE_OF_CONDUCT.md](./CODE_OF_CONDUCT.md) for community standards.


---

## Contributing to the expanded layers (2026+)

The course now spans five layers, and each has its own contribution shape:

- **Labs (`labs/`)** — the most valuable PRs are *measured numbers*: run a lab on your setup and PR your journal results into the SOLUTION file's context (different machines/models produce different numbers; the shape is the lesson). New lab proposals: follow the existing anatomy (README + DATA + SOLUTION), use a real dataset with a card in `datasets/`, and state the prerequisite chapters.
- **Field notes (`field-notes/`)** — incident PRs must cite primary reporting (publication, title, date; link if stable) and follow the existing format: what happened → why (design lens) → lessons → the 30-second interview version. No unsourced incidents.
- **Interview prep (`interview-prep/`)** — new question-bank entries must map to grounding (chapter/lab/field note), and worked answers must carry the reasoning pattern, not just the conclusion.
- **Datasets (`datasets/`)** — new cards must include size, access, license, quirks, and a date-stamp. Dead links are issues; fixed links are PRs.
- **Translation** — the pedagogy contract (short paragraphs, story-first, terms defined on first use) is designed to survive translation. Open an issue before starting a language so efforts don't collide.

**Style:** see `docs/STYLING.md` for the writing contract every layer follows.

## The interview layer accepts contributions too

Question banks round 2 and the coding problems are the highest-value contribution surface: (1) **new questions** must follow the ID scheme and include a worked answer with lab grounding; (2) **new coding problems** need README + SOLUTION with a self-check and the dataset link; (3) **story bank additions** should be real experiences — this course's stories are templates, and your real story beats a fictional one. See `docs/STYLING.md` for the round-2 conventions.

## Round-5 contribution surfaces

The depth pass opened three new contribution lanes: (1) **one-pagers** — a new classic system page must follow the six-block skeleton (three sentences, spine, numbers, failure modes, arms-you-for, AI twist) and cite its sources the way the existing ten do; (2) **rapid-fire kernels** — new questions need the one-sentence kernel and a home deck; (3) **mocks 17+** — the quartet skeleton is mandatory, and the rubric must grade junior/mid/senior/staff (see STYLING.md round-5 conventions).

## Definition of done (the checklist every PR is reviewed against)

A change is done when ALL of these are true:

1. `python3 scripts/validate_content.py` — green (frontmatter, links, fences, counts match `content-stats.json`)
2. `python -m pytest tests/ -q` — green (if you touched `labs/code/`, add/extend a test)
3. Website touched? `cd website && bun run build` — green (CI smoke-tests it too)
4. Counts changed? You ran `validate_content.py --write-stats` AND `sync_website_stats.py`, and prose claims were regenerated from them, not hand-edited
5. New performance claims carry an evidence tag (`docs/STYLING.md`); `[measured]` claims have a REPRO block or an artifact in `docs/audit/artifacts/`
6. Stable IDs untouched (chapters, questions, labs, banks); new content extended the numbering, never renumbered
7. New content justified by a row in `docs/COVERAGE_MATRIX.md`
8. Diff reads as repairs and additions — no cosmetic rewrites of stable files (the no-churn rule)
9. New files linked from their index/README (nothing is orphaned)
10. CHANGELOG.md "Unreleased" section updated for anything user-facing

Reviewers: this list is the review. If any box is unchecked, that's the PR feedback.
