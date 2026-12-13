"use client";

import { useMemo, useState } from "react";

/* ============================================================================
 * The Playground — three illustrative simulations.
 * Everything runs client-side on simple, EXPLAINED models. These are
 * teaching visualizations, NOT production measurements (labeled everywhere).
 * ==========================================================================*/

function Panel({ title, tag, children, note }: {
  title: string; tag: string; children: React.ReactNode; note?: string;
}) {
  return (
    <section className="rounded-2xl border border-slate-200 bg-white p-6 shadow-sm dark:border-slate-800 dark:bg-slate-900">
      <div className="flex flex-wrap items-center justify-between gap-2">
        <h2 className="text-lg font-bold tracking-tight">{title}</h2>
        <span className="rounded-full bg-amber-100 px-2.5 py-0.5 text-[11px] font-semibold uppercase tracking-wide text-amber-700 dark:bg-amber-950 dark:text-amber-300">
          {tag}
        </span>
      </div>
      {note && <p className="mt-1.5 text-xs text-slate-500 dark:text-slate-400">{note}</p>}
      <div className="mt-5">{children}</div>
    </section>
  );
}

/* ---------------- 1. RAG retrieval visualizer ---------------- */
const CORPUS = [
  { id: "k1", text: "Refunds are issued within 30 days of purchase when a receipt is provided. After 30 days, customers receive store credit instead." },
  { id: "k2", text: "The support team answers chat from 9am to 9pm local time, seven days a week, including most holidays." },
  { id: "k3", text: "Annual subscription plans are billed once per year and include a twenty percent discount versus monthly billing." },
  { id: "k4", text: "Password reset links expire after 15 minutes for security. Request a new link from the account settings page." },
  { id: "k5", text: "VAT invoices can be downloaded from the billing portal under Account, Billing, History." },
  { id: "k6", text: "The refund policy for damaged items follows the same 30-day window with photographic evidence required." },
];

function tokenize(s: string): string[] {
  return s.toLowerCase().replace(/[^a-z0-9\s]/g, " ").split(/\s+/).filter((w) => w.length > 2);
}

function bm25Scores(query: string, k1 = 1.2, b = 0.75) {
  const docs = CORPUS.map((d) => tokenize(d.text));
  const N = docs.length;
  const avgdl = docs.reduce((n, d) => n + d.length, 0) / N;
  const df = new Map<string, number>();
  docs.forEach((d) => new Set(d).forEach((w) => df.set(w, (df.get(w) ?? 0) + 1)));
  const q = tokenize(query);
  return CORPUS.map((doc, i) => {
    const tokens = docs[i];
    const tf = new Map<string, number>();
    tokens.forEach((w) => tf.set(w, (tf.get(w) ?? 0) + 1));
    let score = 0;
    for (const term of new Set(q)) {
      const f = tf.get(term) ?? 0;
      const n = df.get(term) ?? 0;
      if (!f || !n) continue;
      const idf = Math.log(1 + (N - n + 0.5) / (n + 0.5));
      score += idf * ((f * (k1 + 1)) / (f + k1 * (1 - b + (b * tokens.length) / avgdl)));
    }
    return { doc, score };
  }).sort((a, b2) => b2.score - a.score);
}

function RagViz() {
  const [query, setQuery] = useState("how do I get my money back");
  const [k, setK] = useState(3);
  const scored = useMemo(() => bm25Scores(query), [query]);
  const max = scored[0]?.score || 1;

  return (
    <Panel title="RAG Retrieval Visualizer" tag="Illustrative model"
      note="A simplified BM25 over a 6-document fixture corpus — real systems add embeddings, hybrid fusion (RRF) and rerankers (Lab a5, coding-11). Watch vocabulary mismatch: paraphrases score 0.">
      <label className="block text-sm font-medium text-slate-700 dark:text-slate-300" htmlFor="rag-q">Your question</label>
      <input id="rag-q" value={query} onChange={(e) => setQuery(e.target.value)}
        className="mt-2 w-full rounded-lg border border-slate-300 bg-white px-3 py-2 text-sm dark:border-slate-700 dark:bg-slate-800"
        placeholder="e.g. what are your support hours" />
      <div className="mt-3 flex items-center gap-3 text-sm">
        <label htmlFor="rag-k">top k = {k}</label>
        <input id="rag-k" type="range" min={1} max={6} value={k} onChange={(e) => setK(Number(e.target.value))}
          className="w-40" aria-label="Number of chunks to retrieve" />
      </div>
      <div className="mt-4 space-y-2">
        {scored.slice(0, k).map(({ doc, score }, i) => (
          <div key={doc.id} className="rounded-lg border border-slate-200 p-3 dark:border-slate-700">
            <div className="flex items-center justify-between text-xs">
              <span className="font-mono font-semibold text-slate-500">{doc.id} {i === 0 ? "· top hit" : ""}</span>
              <span className="text-slate-400">score {score.toFixed(2)}</span>
            </div>
            <div className="mt-1.5 h-1.5 overflow-hidden rounded-full bg-slate-200 dark:bg-slate-700">
              <div className="h-full rounded-full bg-sky-500 transition-all" style={{ width: `${max ? (score / max) * 100 : 0}%` }} />
            </div>
            <p className="mt-2 text-xs leading-relaxed text-slate-600 dark:text-slate-300">{doc.text}</p>
          </div>
        ))}
        {scored[0]?.score === 0 && (
          <p className="rounded-lg bg-amber-50 p-3 text-xs text-amber-700 dark:bg-amber-950/40 dark:text-amber-300">
            Zero scores across the corpus — this is the <strong>vocabulary mismatch</strong> failure. BM25 matches words,
            not meaning; hybrid retrieval (BM25 + vectors) exists precisely to rescue these queries.
          </p>
        )}
      </div>
    </Panel>
  );
}

/* ---------------- 2. LLM token & cost calculator ---------------- */
const TIERS = [
  { name: "Small (8B-class)", inCost: 0.15, outCost: 0.6, ttft: 0.25 },
  { name: "Mid (70B-class)", inCost: 0.8, outCost: 3.2, ttft: 0.5 },
  { name: "Frontier", inCost: 3.0, outCost: 15.0, ttft: 0.9 },
];

function CostCalc() {
  const [calls, setCalls] = useState(100000);
  const [inTok, setInTok] = useState(800);
  const [outTok, setOutTok] = useState(350);
  const [tier, setTier] = useState(2);
  const [cacheRate, setCacheRate] = useState(0);

  const t = TIERS[tier];
  const effectiveIn = inTok * (1 - cacheRate);
  const costPerCall = (effectiveIn * t.inCost + outTok * t.outCost) / 1_000_000;
  const monthly = costPerCall * calls;
  const cachedSaving = (inTok * cacheRate * t.inCost) / 1_000_000 * calls;
  const downMonthly = (() => {
    const dt = TIERS[Math.max(0, tier - 1)];
    return (inTok * dt.inCost + outTok * dt.outCost) / 1_000_000 * calls;
  })();

  const fmt = (n: number) => n >= 1000 ? `$${(n / 1000).toFixed(1)}K` : `$${n.toFixed(2)}`;

  const row = (label: string, node: React.ReactNode, val: string | number) => (
    <div className="grid grid-cols-[140px_1fr_110px] items-center gap-3 py-1.5 text-sm">
      <label htmlFor={label.replace(/\s/g, "")} className="text-slate-600 dark:text-slate-300">{label}</label>
      {node}
      <output className="text-right font-mono text-xs text-slate-500">{val}</output>
    </div>
  );

  return (
    <Panel title="LLM Token & Cost Calculator" tag="List prices — illustrative"
      note="Cost = (input tokens × in-price + output tokens × out-price) per call, at published list prices ($/million tokens). Your negotiated prices will differ — change them in the code when you price your own system (Lab b1, X.4).">
      {row("Requests / month",
        <input id="Requestsmonth" type="range" min={1000} max={10000000} step={1000} value={calls}
          onChange={(e) => setCalls(Number(e.target.value))} className="w-full" aria-label="Requests per month" />,
        calls.toLocaleString())}
      {row("Input tokens / call",
        <input id="Inputtokenscall" type="range" min={100} max={32000} step={100} value={inTok}
          onChange={(e) => setInTok(Number(e.target.value))} className="w-full" aria-label="Input tokens per call" />,
        inTok.toLocaleString())}
      {row("Output tokens / call",
        <input id="Outputtokenscall" type="range" min={50} max={4000} step={50} value={outTok}
          onChange={(e) => setOutTok(Number(e.target.value))} className="w-full" aria-label="Output tokens per call" />,
        outTok.toLocaleString())}
      {row("Model tier",
        <div className="flex gap-1.5" role="radiogroup" aria-label="Model tier">
          {TIERS.map((x, i) => (
            <button key={x.name} role="radio" aria-checked={tier === i} onClick={() => setTier(i)}
              className={`rounded-md px-2.5 py-1 text-xs font-medium ${tier === i ? "bg-sky-600 text-white" : "border border-slate-300 text-slate-600 dark:border-slate-700 dark:text-slate-300"}`}>
              {x.name}
            </button>
          ))}
        </div>,
        `$${t.inCost}/$${t.outCost} per M`)}
      {row("Prompt cache hit rate",
        <input type="range" min={0} max={90} step={5} value={cacheRate * 100}
          onChange={(e) => setCacheRate(Number(e.target.value) / 100)} className="w-full" aria-label="Prompt cache hit rate" />,
        `${Math.round(cacheRate * 100)}%`)}

      <div className="mt-4 grid gap-3 sm:grid-cols-3">
        <div className="rounded-xl bg-slate-50 p-4 text-center dark:bg-slate-800">
          <p className="text-2xl font-bold text-slate-900 dark:text-white">{fmt(monthly)}</p>
          <p className="mt-1 text-xs text-slate-500">per month</p>
        </div>
        <div className="rounded-xl bg-emerald-50 p-4 text-center dark:bg-emerald-950/40">
          <p className="text-2xl font-bold text-emerald-600 dark:text-emerald-400">−{fmt(cachedSaving)}</p>
          <p className="mt-1 text-xs text-slate-500">saved by prompt caching</p>
        </div>
        {tier > 0 && (
          <div className="rounded-xl bg-sky-50 p-4 text-center dark:bg-sky-950/40">
            <p className="text-2xl font-bold text-sky-600 dark:text-sky-400">{fmt(downMonthly)}</p>
            <p className="mt-1 text-xs text-slate-500">if routed one tier down (b6)</p>
          </div>
        )}
      </div>
    </Panel>
  );
}

/* ---------------- 3. Inference batching simulator ---------------- */
function BatchingSim() {
  const [batch, setBatch] = useState(1);
  const [serviceMs, setServiceMs] = useState(80);
  const [windowMs, setWindowMs] = useState(10);

  // illustrative queueing model: with a batching window, effective per-request
  // throughput rises as the window collects more requests (up to batch capacity),
  // while p50 wait grows with the window itself.
  const perReqMs = (serviceMs * Math.ceil(1 / batch) + windowMs) * 1; // simplified
  const throughput = 1000 / (serviceMs / batch + windowMs) * batch;
  const waitP50 = windowMs / 2;
  const latencyP50 = waitP50 + serviceMs;

  return (
    <Panel title="Inference Batching Simulator" tag="Illustrative model"
      note="A simplified model of continuous batching: throughput rises as requests share the GPU, at the price of window-induced queueing latency. Real schedulers interleave token steps (Lab x2, cheatsheet 15) — this is the tradeoff, not the mechanism.">
      <div className="grid grid-cols-[150px_1fr_90px] items-center gap-3 py-1.5 text-sm">
        <label htmlFor="bs" className="text-slate-600 dark:text-slate-300">Max batch size</label>
        <input id="bs" type="range" min={1} max={64} value={batch} onChange={(e) => setBatch(Number(e.target.value))} className="w-full" />
        <output className="text-right font-mono text-xs text-slate-500">{batch}</output>
        <label htmlFor="sm" className="text-slate-600 dark:text-slate-300">Service time (ms/token)</label>
        <input id="sm" type="range" min={5} max={300} step={5} value={serviceMs} onChange={(e) => setServiceMs(Number(e.target.value))} className="w-full" />
        <output className="text-right font-mono text-xs text-slate-500">{serviceMs}</output>
        <label htmlFor="wm" className="text-slate-600 dark:text-slate-300">Batching window (ms)</label>
        <input id="wm" type="range" min={0} max={50} value={windowMs} onChange={(e) => setWindowMs(Number(e.target.value))} className="w-full" />
        <output className="text-right font-mono text-xs text-slate-500">{windowMs}</output>
      </div>

      <div className="mt-4 grid gap-3 sm:grid-cols-3">
        <div className="rounded-xl bg-slate-50 p-4 text-center dark:bg-slate-800">
          <p className="text-2xl font-bold text-slate-900 dark:text-white">{Math.round(throughput)}</p>
          <p className="mt-1 text-xs text-slate-500">requests/sec (illustrative)</p>
        </div>
        <div className="rounded-xl bg-amber-50 p-4 text-center dark:bg-amber-950/40">
          <p className="text-2xl font-bold text-amber-600 dark:text-amber-400">+{Math.round(waitP50)}ms</p>
          <p className="mt-1 text-xs text-slate-500">p50 added queue wait</p>
        </div>
        <div className="rounded-xl bg-rose-50 p-4 text-center dark:bg-rose-950/40">
          <p className="text-2xl font-bold text-rose-600 dark:text-rose-400">{Math.round(latencyP50)}ms</p>
          <p className="mt-1 text-xs text-slate-500">p50 total latency</p>
        </div>
      </div>
      <p className="mt-3 text-xs text-slate-500 dark:text-slate-400">
        Watch the dial: throughput climbs steeply to a knee (memory bandwidth saturates — quantization moves that knee,
        cheatsheet 15), while the window&apos;s cost is a flat latency adder. The design decision: chat endpoints pick small
        windows (TTFT matters); batch endpoints pick large ones (throughput matters).
      </p>
      <input type="hidden" value={perReqMs} />
    </Panel>
  );
}

export function PlaygroundView() {
  const [tab, setTab] = useState<"rag" | "cost" | "batch">("rag");
  return (
    <div className="mx-auto max-w-4xl px-4 py-10 sm:px-6">
      <h1 className="text-3xl font-bold tracking-tight">The Playground</h1>
      <p className="mt-2 max-w-2xl text-slate-500 dark:text-slate-400">
        Interactive engineering visualizers — adjust the inputs, watch the trade-offs move. All three run entirely in
        your browser on simplified, explained models. <strong>Illustrative simulations, not production benchmarks.</strong>
      </p>
      <div role="tablist" aria-label="Playground simulations" className="mt-6 flex gap-1.5 rounded-xl border border-slate-200 p-1 dark:border-slate-800">
        {([["rag", "RAG retrieval"], ["cost", "Token & cost"], ["batch", "Inference batching"]] as const).map(([id, label]) => (
          <button key={id} role="tab" aria-selected={tab === id} onClick={() => setTab(id)}
            className={`flex-1 rounded-lg px-3 py-2 text-sm font-medium ${tab === id ? "bg-sky-600 text-white" : "text-slate-600 hover:text-sky-600 dark:text-slate-300"}`}>
            {label}
          </button>
        ))}
      </div>
      <div className="mt-6">
        {tab === "rag" && <RagViz />}
        {tab === "cost" && <CostCalc />}
        {tab === "batch" && <BatchingSim />}
      </div>
      <p className="mt-8 rounded-xl border border-slate-200 bg-slate-50 p-4 text-xs text-slate-500 dark:border-slate-800 dark:bg-slate-900 dark:text-slate-400">
        More playgrounds are on the backlog: vector-similarity explorer, recommendation pipeline, capacity estimator,
        cache hit-rate simulator — tracked in docs/COVERAGE_MATRIX.md. The executable versions of these ideas live in{" "}
        <code>labs/code/</code> (tested, seeded, measured).
      </p>
    </div>
  );
}
