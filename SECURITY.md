# Security Policy

## Reporting a Vulnerability

If you find a technical inaccuracy that could lead readers to build insecure AI systems — or a flaw in the repository's own executable code — report it privately rather than opening a public issue.

**Preferred:** GitHub's private security advisory: [Report a vulnerability](https://github.com/AdilShamim8/System-Design-For-AI/security/advisories/new). This reaches the maintainer directly and supports credited disclosure.

**Fallback:** security@system-design-for-ai.example (placeholder address — the advisory flow above is the reliable path).

Include: which file, the specific concern, what the correct guidance should be, and supporting sources.

## What's Security-Relevant

- A chapter recommending disabling guardrails without explaining tradeoffs
- A code sample with a known vulnerability (prompt injection, SQL injection)
- A factually wrong claim about a model's safety properties
- A recommendation that could lead to data leakage in multi-tenant systems
- **[2026-12] A flaw in `labs/code/` or `tests/`** — these modules are executable by every learner: anything that makes unexpected network calls, reads outside the repo, or escalates privileges is a P0
- **[2026-12] A flaw in the website** — XSS via lesson Markdown rendering, secrets in the build, or a supply-chain issue in `website/package.json`
- **[2026-12] A flaw in the CI workflows** — anything letting a third party execute code in our Actions context

## What's NOT Security-Relevant

- Typo fixes (open a PR)
- Style complaints (open an issue)
- Pedagogical disagreements (open a discussion)


---

## AI-specific security notes (2026 expansion)

The repository is no longer content-only — it ships executable modules, a test suite, CI workflows, and a website — but the course teaches systems that hold real secrets. Three notes:

- **If you find a vulnerability in the course's example code** (e.g., an unsafe pattern in a lab that could be dangerous if copied into production — the `eval` guard in Lab c1's calculator is a deliberately discussed example), open an issue with the `[security]` label so the *teaching* can be corrected. Example code is read as production advice; that responsibility is taken seriously.
- **Field notes FN-07 and FN-08, and Lab c5's guardrail stack**, are the canonical references for how this course treats prompt injection and agent safety: layered defenses, capability scoping, budgets outside the model, and honest residual-risk statements.
- **The executable modules' promise:** `labs/code/` runs offline by default — no network, no telemetry, no paid APIs. Every dependency is pinned in `labs/requirements.txt`. If a module ever makes an unexpected outbound call on your machine, that is a security report, not a bug ticket.

## What learners can expect

- All executable course code runs **offline by default** — verified by review; report deviations.
- Examples that *do* call external APIs (the LLM-client labs) say so in their README, read keys only from a local `.env` you create, and never print or log your key.
- The CI runs with least-privilege permissions (`contents: read`) on public repo defaults.
