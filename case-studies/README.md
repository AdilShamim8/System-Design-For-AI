# Case Studies — Reference Architectures

Ten original, build-oriented reference designs for the systems interviewers ask about — and the systems teams actually ship. **What these are NOT:** claims about any real company's infrastructure. Publicly documented facts (cited) are separated from proposed designs; every number is tagged `[measured]` (from this course's labs), `[observed]` (cited source), `[heuristic]` (field rule of thumb), or `[illustrative]` (derived example) per the evidence-claims rule in `docs/STYLING.md`.

**How these differ from the mocks:** the 16 [mock interviews](../interview-prep/mock-interviews/) teach the *45-minute performance* — scoping, tradeoffs, curveballs, grading rubrics. These pages teach the *build*: requirements, budgets, APIs, data models, lifecycle, failure handling, deployment. Read the mock before the interview; read the case study before you build.

| # | Case study | Builds on |
|---|---|---|
| [01](./01-assistant-chatgpt-like.md) | A ChatGPT-style assistant | mocks 1/5, B-track, c1/c2 |
| [02](./02-recommender-youtube-style.md) | A YouTube-style recommender | a2/a6/a8, mock 2 |
| [03](./03-enterprise-rag-platform.md) | An enterprise RAG platform | b2/b3/b8, mock 6, cap2 |
| [04](./04-fraud-detection-realtime.md) | Real-time fraud detection | a3/a6/a7, mock 3 |
| [05](./05-coding-agent.md) | A coding agent | c1/c2/c5, cap3, sandboxing |
| [06](./06-deep-research-agent.md) | A deep-research agent | mock 11, Q-AG-13 |
| [07](./07-voice-assistant.md) | A voice assistant | mock 9/14, x3 |
| [08](./08-multi-tenant-ai-platform.md) | A multi-tenant AI platform | mock 12, x2, Q-CC-12 |
| [09](./09-ai-search-engine.md) | An AI-powered search engine | a5, coding-11, B.5 |
| [10](./10-llm-inference-platform.md) | An LLM inference platform | x2/x3, cheatsheet 15 |

**The recurring patterns** (spot them across all ten, because they ARE the course): permission-aware filtering *before* retrieval · degradation ladders (capability drops before availability) · queue depth as the leading indicator · the eval gate as the only referee · traces and citations as data models, not afterthoughts · budgets and permission grids living in config, outside the model. Every case study is one arrangement of the same thirty ideas — that's the point.
