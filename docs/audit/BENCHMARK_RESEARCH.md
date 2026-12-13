# Benchmark Research — Ten Reference Repositories

**Method.** Each repository's public GitHub page and commit history were fetched and inspected on **2026-12-13** (verification date). Findings below are traceable to what the pages actually showed at that time; star counts are GitHub's displayed values and drift. This research records *what each project does effectively and what is relevant to System Design for AI* — principles to adapt with original work, never content to copy. High star counts are treated as evidence of reach, not proof that every design decision is good (several findings below are explicit counter-examples).

**How this document feeds the work.** The synthesis (§11) maps each adoptable principle to a concrete change in this repository; the audit (`REPOSITORY_AUDIT.md`) maps current weaknesses; the two together drive the remediation plan.

---

## 1. donnemartin/system-design-primer

**Stars/recency (2026-12-13):** ~380k · last commit Mar 20, 2026 (~9 months stale) · 343 commits.

**Structure.** A monolith README navigated by a giant nested anchor TOC ("Index of system design topics"), with translation READMEs (`README-ja.md`, `README-zh-Hans.md`, `README-zh-Tw.md`), hands-on content split out (`solutions/`, `resources/flash_cards/`), and a packaging script (`generate-epub.sh`). Top level: `.github`, `images/`, `resources/`, `solutions/`, plus `TRANSLATIONS.md`, `CONTRIBUTING.md`.

**What it does well (adaptable principles):**
1. **Spaced-repetition flashcards shipped with the reference** — recall support as a first-class artifact ("great for use on-the-go"), not an afterthought.
2. **Worked exercises with linked solutions + a repeatable interview method** — a 4-step framework for approaching any design question, plus an explicit trade-off stance ("everything is a trade-off"), plus study-plan tables with time estimates per depth level.

**What it does badly (do not copy):**
- The single-file README monolith is the canonical scale failure: all reference content inline, navigated only by anchors. At our scale this would be a 300KB README.
- Stale sections ("under development" flags, many links routing through web.archive.org because originals died) and ~9 months of no maintenance — evidence that monoliths rot quietly.

## 2. codecrafters-io/build-your-own-x

**Stars/recency (2026-12-13):** ~569k · last commit Nov 19, 2026 (~3.5 weeks old) · 662 commits.

**Structure.** A single awesome-list README: TOC of ~31 anchors, then one "Build your own X" section per technology, one tutorial per bullet, language-prefixed, with [video]/[pdf] medium tags. Top level: no folders — `.github`, `ISSUE_TEMPLATE.md`, `README.md`, a banner image. License: CC0.

**What it does well (adaptable):**
1. **One clear activity framing** ("Build your own X") tied to a learning philosophy (the Feynman quote) — every entry is a *thing you build*, which matches our READ → DO → BREAK → PERFORM → REVIEW method.
2. **Uniform, scannable entry format** — language prefix, one item per bullet, medium tags — you know what you're clicking before you click.

**What it does badly:** an "Uncategorized" catch-all dumping ~50 tutorials unsorted, and wildly uneven depth (single-item sections) — evidence that curation, not volume, is the scarce resource.

## 3. kamranahmedse/developer-roadmap

**Stars/recency (2026-12-13):** ~374k · last commit Dec 10, 2026 (3 days old) · 8,134 commits.

**Structure.** README is a portal to roadmap.sh: every roadmap linked inline, **beginner variants via URL parameters** (`?r=frontend-beginner`), best-practices and self-test "questions" links. Crucially, the "Repository Structure" section documents the content contract: `roadmaps/<roadmap-slug>/content/<topic-slug>@<node-id>.md` — **one Markdown file per roadmap topic, auto-synced to the site**. Top level: `roadmaps/`, `scripts/`, `.github`, pnpm workspace files.

**What it does well (adaptable):**
1. **The repo IS the content source of truth; the website is a renderer.** Small, reviewable per-topic files; merged changes sync to the site automatically. This is the architecture our website should keep (canonical Markdown in-repo, website reads it).
2. **Beginner variants per role path** + a "get started" path-picker page + self-test questions per skill.

**What it does badly:** the README is an advertisement for the external site — a giant link list duplicating site navigation, a social-sharing plug, and little about the repo itself. Counter-principle: **GitHub must be the complete standalone experience; the site is complementary.**

## 4. EbookFoundation/free-programming-books

**Stars/recency (2026-12-13):** ~404k · last commit Dec 10, 2026 (3 days old) · 10,353 commits.

**Structure.** README is a front-matter + two-dimensional index only: by genre (books, courses, casts, cheatsheets, interactive, playgrounds) and then by language, each pointing to a separate file with a strict naming convention (`free-programming-books-{lang}.md`). Top level: `books/`, `casts/`, `courses/`, `docs/`, `more/`, `scripts/`, `_includes/`. Full contribution governance: CONTRIBUTING, newcomer HOWTO, CoC with translations, per-file CC BY 4.0.

**What it does well (adaptable):**
1. **The strongest "split huge content" model studied: every list is a small, scoped file**, so contributors edit one small file instead of a monolith, and review diffs are tiny.
2. **Complete contribution pipeline** — newcomer HOWTO ("If you're new to GitHub, welcome!"), search site, prebuilt share links, good-first-issue badge links.

**What it does badly:** uneven granularity (the largest audience — English — is crammed into two giant files while small languages get dedicated ones) and a heavy merge backlog (99 open PRs). Counter-principle: **granularity should follow audience size, not inversely.**

## 5. ossu/computer-science

**Stars/recency (2026-12-13):** ~213k · last commit Dec 9, 2026 (4 days old) · 1,113 commits.

**Structure.** Long README holding the whole curriculum as course tables (Course, Duration, **Effort in hours/week**, Prerequisites, Discord link per course), extras split to `extras/`. Supporting docs: FAQ, HELP, CURRICULAR_GUIDELINES, CONTRIBUTING, CHANGELOG. Website: cs.ossu.dev.

**What it does well (adaptable):**
1. **Concrete workload estimates in every row** — duration × hours/week, plus a linked planning spreadsheet with an honest "20 hours/week ≈ 2 years" statement.
2. **Learner scaffolding:** per-course prerequisites, "alternative" links when a course disappears, and fork-and-✅ progress tracking.

**What it does badly:** heavy dependence on external MOOCs that can paywall or vanish (the README itself concedes this), and a flat one-file curriculum. Counter-principle: **self-contained labs beat linked-out dependencies for the core path.**

---

## 6. chiphuyen/machine-learning-systems-design

**Stars/recency (2026-12-13):** ~10.8k · last commit Jun 22, 2022 (~4.5 years stale) · 9 commits.

**Structure.** Minimal README: Contribute, Acknowledgment, a dangling empty "Citation" heading. Content is the booklet (built via a Node/magicbook toolchain) plus `answers/` — 27 open-ended system-design questions with community answers. Build artifacts (`build/`) committed into the tree.

**What it does well (adaptable):**
1. **Scope disambiguation in the description** — "NOT the repo for the book *Designing Machine Learning Systems* (that's `dmls-book`)" — telling readers what a repo is *not* prevents the most common confusion.
2. **Exercises with a dedicated answers folder** — active-recall built into the material.

**What it does badly:** abandoned and uncurated; build output committed; a hard-to-reproduce custom toolchain. Counter-principles: **keep generated artifacts out of the tree; keep the README alive; use boring, reproducible tooling.**

## 7. DataTalksClub/mlops-zoomcamp

**Stars/recency (2026-12-13):** ~15.7k · last commit Dec 9, 2026 (4 days old) · 651 commits.

**Structure.** README as a course hub: Quick Links table, explicit prerequisites (Python, Docker, CLI, ML background), a Live-vs-Self-Paced expectations table, syllabus linking 1:1 to numbered folders `01-intro` … `07-project`, each module with homework, final project, certificate, FAQ. Some broken badge image links; internal scaffolding (`.tmp/`, `generate/`, `research/`) sits at top level.

**What it does well (adaptable):**
1. **README as course hub with a 1:1 numbered-folder ↔ syllabus mapping** — learners can predict where anything lives.
2. **Honest expectations management** — explicit prerequisites, an honest "no live cohort planned" statement, self-paced guidance.

**What it does badly:** tooling directories mixed with learner-facing modules; empty badge links. Counter-principle: **separate the scaffolding from the learning surface.**

## 8. microsoft/ai-agents-for-beginners

**Stars/recency (2026-12-13):** ~83.0k · last commit Dec 13, 2026 (day of verification) · 2,426 commits · MIT.

**Structure.** 18 numbered lesson dirs (`00-course-setup` … `18-securing-ai-agents`), each lesson = README + video + Python/.NET samples + extra resources, indexed in a Lessons table (Text & Code / Video / Extra Learning columns). Full ops scaffolding: CONTRIBUTING, CODE_OF_CONDUCT, SECURITY, SUPPORT, CHANGELOG, **AGENTS.md**, STUDY_GUIDE.md. ~52 translations stored in-repo with sparse-checkout instructions to mitigate clone bloat.

**What it does well (adaptable):**
1. **A stated, enforced per-lesson contract** ("each lesson includes…") indexed consistently — the reader always knows what a lesson contains before opening it.
2. **The most complete community/ops scaffolding of the ten**, including an AGENTS.md so AI agents preserve quality — plus a separate STUDY_GUIDE for pathing while lessons stay standalone.

**What it does badly:** ~52 translations in-repo massively inflating clones (they need the sparse-checkout docs *because of the bloat*), and vendor lock-in for prerequisites (Microsoft Foundry/Azure). Counter-principles: **translations out-of-repo or on a branch; tool-agnostic setup for the default path.**

## 9. ombharatiya/ai-system-design-guide

**Stars/recency (2026-12-13):** ~5.0k · last commit Nov 10, 2026 (~1 month old) · 214 commits · MIT. Self-describes as a "Living Book" with dated refresh batches.

**Structure.** 20 numbered chapter dirs (`00-interview-prep` … `19-multimodal-generation`) plus PATTERNS, GLOSSARY, RESEARCH-RADAR, TRANSITION_GUIDE. README: a **Quick Navigation table routing by learner intent** ("I want to… prep interviews / learn RAG / agents / evals / FinOps"), a path flowchart, a self-comparison table vs printed books, an ASCII directory tree, a 15-case case-study index, FAQ, Living Book freshness section.

**What it does well (adaptable):**
1. **Intent-based navigation** — routing by learner goal rather than chapter order; the strongest navigation idea of the ten for a multi-topic reference.
2. **Explicit freshness** — dated refresh batches and a "Living Book" section make content recency a visible feature.

**What it does badly:** the two key mermaid diagrams rendered only as "Loading" placeholders (client-side mermaid fragility) and promotion links before any content. Counter-principles: **diagrams must render statically on GitHub; the first screenful must teach, not sell.**

## 10. the-full-stack/the-full-stack-website (formerly full-stack-deep-learning/website)

**Stars/recency (2026-12-13):** ~1.4k · last commit Dec 5, 2026 (8 days old) · 642 commits. The old org URL still works via GitHub redirect.

**Structure.** Site-as-repo: mkdocs + Makefile (`make setup` with uv, `make serve`, `make deploy`), content in `docs/`, `mkdocs.yml` as the single nav config, automated deploy via GitHub Action. The README orients site developers only — build tooling and a pandoc/sed lecture-notes ingestion pipeline; zero course overview, no navigation into content.

**What it does well (adaptable):**
1. **One-command reproducible publishing** — `make setup/serve/deploy` with content isolated from tooling; the site is trivially rebuildable.
2. **A documented content-ingestion pipeline** — turning messy source material into site content is a repeatable, teachable process.

**What it does badly:** the README is for maintainers, not learners — no front door. Counter-principle: **a course repo's README is the front door; maintainer docs live elsewhere.**

---

## 11. Synthesis — what System Design for AI adopts, and what it refuses

**Adopted principles (each mapped to concrete work in this repository):**

| # | Principle (source) | How we adapt it (original work) |
|---|---|---|
| A1 | Per-topic files, repo as source of truth, site as renderer (roadmap.sh, free-programming-books) | Already our architecture (canonical Markdown, Next.js reads it). The audit enforces it: no content lives only on the website. |
| A2 | Intent-based navigation (ai-system-design-guide) | A "Start here by goal" table at the top of the README and in `00-start-here` — routing by job-to-be-done, not only by chapter order. |
| A3 | Workload estimates in every row (ossu) | Chapter/lab metadata carries time estimates; the coverage matrix and curriculum index show them. |
| A4 | Enforced per-item contract (ai-agents-for-beginners' "each lesson includes…") | The lab contract (README/DATA/SOLUTION + reproducibility fields) becomes a validated schema, not a convention. |
| A5 | Exercises + answers as first-class (primer, chip's repo) | Already ours (labs + banks); extended by making solutions carry self-checks and provenance. |
| A6 | Complete ops scaffolding incl. AGENTS.md (microsoft) | We add SECURITY.md, CHANGELOG.md, issue forms, PR template, and an AGENTS.md this round. |
| A7 | Front door is for learners; maintainer docs elsewhere (counter-example driven) | Root README restructured learner-first; audit/build docs live in `docs/`. |
| A8 | Boring, reproducible tooling; no build artifacts in tree (chip counter-example) | Pip + venv + pinned `requirements.txt`; standalone Next.js build; no committed build output. |
| A9 | Honest expectations (mlops-zoomcamp) | Prerequisites stated per path; unverified numbers labeled as such; the audit documents what we could not verify. |
| A10 | Freshness as a visible feature (ai-system-design-guide) | Provenance dates on measurements; a change log; release notes. |

**Refused (explicit counter-principles):** single-file monoliths (primer, build-your-own-x); README-as-ad for an external site (roadmap.sh); client-side-rendered diagrams that show "Loading" on GitHub (ai-system-design-guide); translations in-repo (microsoft); vendor-locked prerequisites (microsoft); committed build artifacts (chip); promotion above content (ai-system-design-guide); link-rot to external MOOCs for the core path (ossu).

**Stars are not validation.** Three of the ten (primer, chip, full-stack) show that reach can persist for years *after* maintenance stops — reach measures past usefulness, not current quality. Our decisions below cite the principle, not the star count.

---

## 12. Verification log

| Repository | Fetched | Source |
|---|---|---|
| donnemartin/system-design-primer | 2026-12-13 | github.com repo page + /commits |
| codecrafters-io/build-your-own-x | 2026-12-13 | github.com repo page + /commits |
| kamranahmedse/developer-roadmap | 2026-12-13 | github.com repo page + /commits |
| EbookFoundation/free-programming-books | 2026-12-13 | github.com repo page + /commits |
| ossu/computer-science | 2026-12-13 | github.com repo page + /commits |
| chiphuyen/machine-learning-systems-design | 2026-12-13 | github.com repo page + /commits |
| DataTalksClub/mlops-zoomcamp | 2026-12-13 | github.com repo page + /commits |
| microsoft/ai-agents-for-beginners | 2026-12-13 | github.com repo page + /commits |
| ombharatiya/ai-system-design-guide | 2026-12-13 | github.com repo page + /commits |
| the-full-stack/the-full-stack-website | 2026-12-13 | github.com repo page + /commits |

Star counts are GitHub-displayed values at fetch time and drift; the durable facts are the structural findings and the recency dates. No content, code, diagrams, or branding from any of these repositories was copied — only principles, each adapted with original work and original writing.
