# START HERE — your first 10 minutes

New to the repo? This page gets you oriented and into your first chapter before your coffee cools. (Prefer a website? The whole course also lives at [adilshamim8.github.io/System-Design-For-AI](https://adilshamim8.github.io/System-Design-For-AI/) — same content, searchable, with progress tracking and 10 interactive simulators.)

## What is "system design for AI" (30 seconds)

Building an AI demo is easy; **keeping it alive is engineering**. System design is the skill of deciding — before you build — how the pieces fit: where the data lives, what happens when a machine dies, why the answer is slow, what it costs, and what breaks at 3 a.m. This course teaches that skill by making you build, break, and defend working mini-systems on real data.

## Who it's for (pick your line)

- **"I'm new to AI systems"** → start at chapter [`0.0`](./chapters/00-start-here/0.0-the-friday-night-problem.md). No AI background assumed; Python + high-school math is enough. The course carries you forward.
- **"I'm a software engineer"** → you already know APIs and databases; skim Module 0, then go straight to Track B ([`B.0`](./chapters/02-genai-system-design/B.0-the-box-that-predicts-the-next-word.md)) for LLM systems and Track D ([`D.0`](./chapters/06-distributed-systems/D.0-three-copies-of-the-truth.md)) for the substrate.
- **"I'm an ML engineer"** → you know training; the gaps that matter to you are serving, drift, and feedback loops: Track A labs, then [X.0](./chapters/04-cross-cutting/X.0-the-pipes-behind-the-magic.md).
- **"I have an interview coming"** → [the framework](./interview-prep/01-the-framework.md), then the [7-day sprint](./interview-prep/17-the-7-day-sprint.md). If it's this week: sprint. If it's this month: framework + one mock per weekend.

## Your first week (the whole plan)

1. **Day 1:** chapter 0.0 (20 min) — the Friday-night problem, and why "just call the API" isn't a design.
2. **Day 2:** chapters 0.1–0.2 — how AI breaks differently, and the six words (latency, throughput, availability, consistency, cost, fidelity) that unlock every design conversation.
3. **Day 3:** [Lab 0](./labs/setup/) — set up the environment (15 min, free).
4. **Day 4:** chapter [A.0](./chapters/01-ml-system-design/A.0-the-model-that-got-worse-on-monday.md) + start [lab a1](./labs/track-a/lab-a1/README.md) — your first recommender on real movie data.
5. **Day 5:** try one [playground sim](https://adilshamim8.github.io/System-Design-For-AI/playground/) (the RAG retriever) and one [flashcard deck](./interview-prep/flashcards/) — the review loop starts now.

After that, follow [PROGRESS.md](./PROGRESS.md) — it's the checkbox file that tracks the whole course.

## What you'll actually build (not slides)

A recommender on real ratings → a hybrid search engine → a RAG chatbot with measured retrieval quality → an agent you code from scratch → a ring-sharded, replicated key-value store → a crash-recoverable durable agent → and a [flagship capstone](./chapters/05-design-studio/S.5-the-assistant-that-survives-restarts.md) that integrates all of it. Nine runnable modules ship with the repo (`labs/code/`), each tested in CI, all offline and free.

## The rules of the course

1. **READ → DO → BREAK → PERFORM → REVIEW.** Every topic hits all five. Don't skip DO — the reading doesn't stick without it.
2. **Numbers or it didn't happen.** Every performance claim in this course carries a tag — `[measured]`, `[observed]`, `[heuristic]`, or `[illustrative]`. Learn to tag your own claims; interviewers notice.
3. **Breaking things is the curriculum.** Every lab has a failure-injection checklist. If you haven't watched it fail, you haven't built it.

## FAQ (the 30-second version)

- **Do I need to pay for APIs?** No. Everything runs offline on seeded fixtures or free datasets; the paid-API extensions are optional and clearly marked ($0–5 total if you do them).
- **Do I need a GPU?** No.
- **Do I need the books?** No. The course is self-contained; the five professional books it draws *concepts* from are optional further reading — see [the reading library](./docs/learn/READING_LIBRARY.md).
- **How do I contribute?** [CONTRIBUTING.md](./CONTRIBUTING.md) — fixes, new experiments, translations, all welcome.

---

*Ready? Chapter [0.0 — the Friday-night problem](./chapters/00-start-here/0.0-the-friday-night-problem.md) is a 20-minute read that starts with a production incident.*
