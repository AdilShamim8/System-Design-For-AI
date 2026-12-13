# GitHub Pages Migration Report — System Design for AI

**Date:** 2026-12-13 · **Executor:** AI agent under the maintainer's standing one-commit-at-a-time protocol
**Verified deployed commit:** `490e26b` · **Deployment workflow run:** https://github.com/AdilShamim8/System-Design-For-AI/actions/runs/49069260491
**Public URL (live, verified):** https://adilshamim8.github.io/System-Design-For-AI/

---

## 1. Initial website audit (what existed before this round)

| Aspect | Finding | Action taken |
|---|---|---|
| Framework | Next.js 16 (App Router, Turbopack) + React 19 + Tailwind 4 + shadcn/radix; heavy unused dep tree (prisma, next-auth, next-intl, dnd-kit…) — but pinned by bun.lock | **Stack retained** (per mission: no unnecessary rebuild); prisma client + db lib removed (static site has no database) |
| Output mode | `output: "standalone"` — requires a Node server; impossible on Pages | Switched to `output: "export"` |
| basePath | none — every asset URL assumed site-root | `basePath: "/System-Design-For-AI"` + `trailingSlash: true` |
| Content delivery | runtime API routes (`/api/chapters`) reading the filesystem with fs — cannot survive static export | **Deleted the API routes**; replaced with build-time content generation (`scripts/generate-content.mjs` → 17 static JSON files under `public/content/`) |
| Typecheck | `typescript.ignoreBuildErrors: true`, and the build was broken-ish: missing `use-mobile` hook (tsc fails) | Restored the hook; `ignoreBuildErrors: false`; tsc is now clean and runs in CI |
| Site identity | single 1,614-line `page.tsx` doing everything; no sitemap/robots/OG image; canonical/SEO absent | Full route architecture (below); sitemap.xml (66 URLs), robots.txt, OG metadata + original OG image |
| Accessibility | skip-link existed; no aria on the mobile menu button; tables could overflow | Skip-link preserved; `aria-label/expanded` added; all tables wrapped in scroll containers; keyboard-navigable search (⌘K) with proper `role=combobox` semantics |
| Counts | stats hardcoded in JSX (drifted before) | Reads generated snapshot from `docs/content-stats.json` (single source of truth) via `website/src/lib/content-stats.ts` |

## 2. Architecture decisions

1. **Build-time content pipeline, not runtime.** `scripts/generate-content.mjs` parses the repo's Markdown (frontmatter, TOCs, lab meta-tables, Q-bank splits, flashcard pairs, glossary terms) into JSON once per build. The site is a pure renderer — same architecture as the roadmap.sh model validated in our benchmark research. Nothing is website-only; GitHub remains the complete experience.
2. **Static export + `generateStaticParams` everywhere.** Every dynamic route (chapters via catch-all, labs, case studies, coding, mocks, one-pagers, cheatsheets, field notes, datasets) pre-renders at build time; there are no server components doing IO and no client fetch waterfall except the one JSON per collection.
3. **Client-side interactivity where it belongs.** Progress/bookmarks in localStorage (`sd4ai:` prefix, export/import/reset built in); search over a 301-entry build-time index with a ⌘K overlay; the mock timer and flashcard flip are plain client state. No accounts, no tracking, no third-party scripts.
4. **Playground honesty.** Three visualizers (RAG retrieval with real BM25 math, token-cost calculator with published list prices, batching simulator with an explicit simplified model) — each panel carries an "Illustrative model" tag and a note pointing at the real labs (`labs/code/`) where measured versions live. The mission's requirement that simulations never masquerade as measurements is enforced in the UI itself.
5. **SEO on a static host.** sitemap.xml + robots.txt generated into `public/` at content-generation time (no runtime routes possible); per-page metadata via `generateMetadata`; canonical URLs; `metadataBase` set to the Pages URL.
6. **One deploy pipeline.** `website-build.yml` retired; `deploy-pages.yml` is the single pipeline (validate → build → smoke → deploy) using the official actions; `content-integrity.yml` remains the repo-wide content gate.

## 3. Implemented features (mapped to mission phases)

- **Phase 3 (design):** premium homepage with all 12 required elements — identity + value proposition, Start Learning, Explore Roadmap, GitHub link, visual roadmap teaser, auto-generated statistics, role-based paths (4), featured case studies (3), featured labs (6), the five-step methodology, community section, license + maintainer. Light/dark with no-flash bootstrap; responsive at every breakpoint; original design throughout.
- **Phase 4 (all resources):** chapters (40), labs (28, with DATA/SOLUTION tabs), case studies (10), question banks (67 questions with hidden solutions), coding (12), mocks (16, with a 45-min timer), flashcards (10 decks / 232 cards, flip interaction), one-pagers (10), cheatsheets (15), field notes (12), dataset cards (12), glossary (81 terms), diagrams notes linked via GitHub. Every published Markdown resource is either rendered or canonical-linked.
- **Phase 5 (reading experience):** collapsible curriculum sidebar, breadcrumbs, learning-objective callout, active-TOC scroll-spy, prev/next, mark-as-complete, edit-on-GitHub + report-an-issue links, safe rendering (no raw HTML — `rehype-raw` deliberately absent), Mermaid with theme awareness and source-shown fallback.
- **Phase 6 (roadmap):** interactive stage spine over real chapters with completion badges, four role paths (beginner/SWE/MLE/AIE) that dim off-path stages, diagram/list toggle for keyboard users, prerequisites per chapter frontmatter.
- **Phase 7 (playground):** 3 high-quality simulations (the mission asked for one first — done, plus two more).
- **Phase 8 (progress):** completion tracking, roadmap progress, localStorage-only with an on-site explanation.
- **Phase 9 (search/SEO):** ⌘K search (301 entries, category chips, full keyboard nav), sitemap (66 URLs), robots, OG image (original, PIL-generated), canonical metadata.

## 4. Changed files (summary)

| Area | Files |
|---|---|
| Pipeline | `scripts/generate-content.mjs` (new), `scripts/sd4ai_og_image.py` (new), `scripts/sd4ai_gp_routes.py`, `scripts/sd4ai_gsp.py` (records of generation) |
| Config | `website/next.config.ts` (export+basePath), `website/package.json` (scripts), `.gitignore` |
| Core lib | `website/src/lib/content.ts` (new), `website/src/lib/progress.ts` (new); `db.ts` removed |
| Components (new) | `MarkdownDoc.tsx`, `SiteChrome.tsx`, `ChapterViews.tsx`, `DocViews.tsx`, `InterviewViews.tsx`, `ReferenceViews.tsx`, `HomeView.tsx`, `RoadmapView.tsx`, `PlaygroundViews.tsx`, `SearchOverlay.tsx` |
| Routes (new) | `/learn` + `/learn/[...slug]`, `/roadmap`, `/labs/[group]/[id]`, `/case-studies/[slug]`, `/interview` hub + banks + coding + mocks + flashcards + one-pagers (index+detail), `/cheatsheets/[slug]`, `/field-notes/[slug]`, `/datasets/[slug]`, `/glossary`, `/playground`, `not-found.tsx` |
| Removed | `src/app/api/**` (runtime routes), `website-build.yml` (duplicate pipeline), `src/lib/db.ts` |
| Docs | README website section, `website/README.md`, `docs/GROWTH.md`, this report |

## 5. Build and test results

| Check | Result |
|---|---|
| `bunx tsc --noEmit` (website) | **clean** (was failing pre-migration) |
| `python -m pytest tests/ -q` | **15 passed** |
| `python3 scripts/validate_content.py` | **ALL CONTENT CHECKS GREEN** |
| `bun run build` (static export) | **success** — 40 chapter pages + all collection routes SSG |
| Local smoke under exact production mount (`/System-Design-For-AI/`) | **30/30 routes 200** + intended-404 verified |
| Workflow smoke job (same 20-route test in CI) | **passed** (run 49069260491) |
| Artifact secret scan (ghp_/sk-/AKIA patterns) | **none found** |
| `content-integrity` workflow | **success** |
| Live public verification (after deploy) | home 200 · chapters 200 · labs 200 · case studies 200 · banks/flashcards/mocks 200 · cheatsheets/glossary 200 · playground 200 · stats.json 200 · og-image.png 200 · sitemap.xml 200 · wrong-URL → custom 404 |

## 6. Deployment status

- **Live:** https://adilshamim8.github.io/System-Design-For-AI/ — verified end-to-end **after** deployment at commit `490e26b`, workflow run https://github.com/AdilShamim8/System-Design-For-AI/actions/runs/49069260491.
- **Repo homepage** (GitHub About field) set to the Pages URL via API.
- **Trigger:** pushes to `main` + manual `workflow_dispatch`; PRs validate but never deploy (deploy job is `if: github.ref == 'refs/heads/main'`).

## 7. Remaining limitations

1. **Pages source still reads `build_type: legacy` in the API.** The token in use cannot flip it (PATCH `/pages` → 404; the fine-grained PAT lacks the *Pages: write* administration scope). Consequence: every push to `main` ALSO queues a legacy Jekyll "pages build and deployment" run alongside our workflow. Our Actions deployments supersede it when they complete later, but the race is untidy — and if our workflow ever fails, the Jekyll build could publish raw repo files over the site.
2. Playground: 4 of the 7 mission suggestions remain backlog (vector-similarity explorer, recommendation pipeline, capacity estimator, cache hit-rate) — tracked on the page itself.
3. Search is substring-based over titles+context — deliberately simple and fast; fuzzy matching is backlog.
4. The 232-card count is the mechanical `> `-line count (documented in the audit round); a handful of prose cards may differ.

## 8. Maintainer actions required (one click + one optional)

**Required — switch the Pages source to GitHub Actions** (ends the legacy race described above):
1. Open https://github.com/AdilShamim8/System-Design-For-AI/settings/pages
2. Under **Build and deployment → Source**, click **Branch-based deployments (legacy)** and choose **GitHub Actions**.
3. Re-run the `deploy-pages` workflow once (Actions → deploy-pages → Run workflow) and confirm the site is still 200.

**Optional:**
- Rotate the GitHub token used in this session (it was shared in plaintext chat).
- Verify the social preview by pasting the site URL into a card validator (the OG image is original artwork with verified counts).

## 9. Verification log (post-deploy, 2026-12-13)

```
GET /                                                -> 200 (new app: skip-link + basePath assets present)
GET /learn/                                          -> 200
GET /learn/00-start-here/0.0-the-friday-night-problem -> 200
GET /learn/01-ml-system-design/A.5-the-3am-fraud-alarm -> 200
GET /roadmap/                                        -> 200
GET /labs/track-b/lab-b3/                            -> 200
GET /case-studies/10-llm-inference-platform/         -> 200
GET /interview/banks/  /flashcards/  /mocks/mock-1…   -> 200 ×3
GET /cheatsheets/05-latency-numbers/  /glossary/     -> 200 ×2
GET /playground/                                     -> 200
GET /content/stats.json  /og-image.png  /sitemap.xml -> 200 ×3
GET /definitely-not-a-page/                          -> 404 (custom page)
Homepage stats render 40 / 16 / 67 / 232 — matching docs/content-stats.json exactly.
```
