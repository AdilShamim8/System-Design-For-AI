# labs/code/ — The Runnable Flagship Modules

The course's labs are Markdown-guided (README + DATA + SOLUTION). This directory adds the **executable core**: small, dependency-light Python modules that make the flagship systems *runnable and testable* — the "testable evidence" layer the mission's Phase 5 asked for. Each module is:

- **Self-contained** — stdlib + numpy/pandas/sklearn only (all pinned in `labs/requirements.txt`); no network, no paid APIs, seeds fixed.
- **Tested** — `tests/` (repo root) runs the suite in CI and locally: `python -m pytest tests/ -q`.
- **Honest** — results print with the `[measured]`/`[illustrative]` tags per `docs/STYLING.md`, and each module's docstring carries a mini-REPRO (versions, seed, what a run produces).

## The modules

| Module | Lab it makes runnable | What it does |
|---|---|---|
| [`recommender/`](./recommender/) | a2, a8 | Item-item CF + popularity baseline + the exploration quota, on synthetic (seeded, Zipf-shaped) ratings |
| [`hybrid_search/`](./hybrid_search/) | a5, coding-11 | BM25 + a mock-vector ranker + RRF fusion + NDCG@10 eval — the hybrid-beats-single demonstration on a fixture corpus |
| [`rag_eval/`](./rag_eval/) | b2/b8 | A deterministic mock-RAG pipeline (retrieve → grounded-generate stub → faithfulness/groundedness checks) with a 20-question golden set |
| [`agent/`](./agent/) | c1, c2 | The agent loop: budgets outside the model, tool registry with the six-item contract, errors-as-data, +1-step recovery |
| [`server/`](./server/) | a1, x2 | The model-serving FastAPI app (fake model, real contract) + the load-test driver that produces the SLO table |

Each subdirectory has a `README.md` (how it maps to the lab chapters), the module(s), and a fixtures file if needed. The `SOLUTION.md` labs still teach the *reasoning*; these modules let you run, break, and test the systems for real.

## Run them

```bash
python -m venv .venv && source .venv/bin/activate   # once
pip install -r labs/requirements.txt               # pinned
python -m labs.code.recommender.run     # prints measured results + writes artifacts/json
python -m labs.code.hybrid_search.run
python -m labs.code.rag_eval.run
python -m labs.code.agent.run
python -m labs.code.server.run          # starts :8100; then run load_test in another shell
python -m pytest tests/ -q              # the full suite
```

All entry points are seed-fixed and finish in seconds on a laptop CPU. Outputs land in `docs/audit/artifacts/` (JSON) with the git SHA of the run when available.
