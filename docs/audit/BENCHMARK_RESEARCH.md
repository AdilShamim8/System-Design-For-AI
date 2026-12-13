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
