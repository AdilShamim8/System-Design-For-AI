"use client";

import React, { useMemo, useState } from "react";

/* ============================================================================
 * The Playground — ten illustrative simulations, all client-side.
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


/* ---------------- 4. Replication lag & stale-read simulator ---------------- */
function ReplicationSim() {
  const [lag, setLag] = useState(0.4);
  const [rate, setRate] = useState(50);
  const [readReplica, setReadReplica] = useState(60);

  // Model: each write is acknowledged at W of N replicas; the remaining N-W
  // catch up after `lag` seconds. A read hitting a not-yet-caught-up replica
  // is stale. With random routing, stale probability = fraction of reads sent
  // to replicas × probability that replica lags (lag > 0 assumed at the tail).
  // We model the lagging fraction as lag/(lag+1): heavier lag = more stale window.
  const laggingFraction = lag / (lag + 1);
  const stalePct = (readReplica / 100) * laggingFraction * 100;
  const freshAfterAck = 2 + 2 > 3; // R=2,W=2,N=3: quorum overlap guarantees freshness

  return (
    <Panel title="Replication Lag & Stale Reads" tag="Illustrative model"
      note="Async replicas acknowledge fast but catch up late. Stale-read chance ≈ (share of reads routed to replicas) × (lagging fraction). With a quorum read (R+W>N — D.0), the overlap guarantees freshness after ack, at +1 round trip. Lab d2 measures this for real.">
      <div className="grid grid-cols-[150px_1fr_90px] items-center gap-3 py-1.5 text-sm">
        <label htmlFor="rl" className="text-slate-600 dark:text-slate-300">Replica lag (s)</label>
        <input id="rl" type="range" min={0.05} max={5} step={0.05} value={lag} onChange={(e) => setLag(Number(e.target.value))} className="w-full" />
        <output className="text-right font-mono text-xs text-slate-500">{lag.toFixed(2)}s</output>
        <label htmlFor="rq" className="text-slate-600 dark:text-slate-300">Reads to replicas (%)</label>
        <input id="rq" type="range" min={0} max={100} step={5} value={readReplica} onChange={(e) => setReadReplica(Number(e.target.value))} className="w-full" />
        <output className="text-right font-mono text-xs text-slate-500">{readReplica}%</output>
        <label htmlFor="wr" className="text-slate-600 dark:text-slate-300">Write rate (writes/s)</label>
        <input id="wr" type="range" min={1} max={500} step={1} value={rate} onChange={(e) => setRate(Number(e.target.value))} className="w-full" />
        <output className="text-right font-mono text-xs text-slate-500">{rate}/s</output>
      </div>
      <div className="mt-4 grid gap-3 sm:grid-cols-3">
        <div className="rounded-xl bg-rose-50 p-4 text-center dark:bg-rose-950/40">
          <p className="text-2xl font-bold text-rose-600 dark:text-rose-400">{stalePct.toFixed(1)}%</p>
          <p className="mt-1 text-xs text-slate-500">stale-read chance (R=1)</p>
        </div>
        <div className="rounded-xl bg-slate-50 p-4 text-center dark:bg-slate-800">
          <p className="text-2xl font-bold text-slate-900 dark:text-white">{(rate * stalePct / 100).toFixed(1)}</p>
          <p className="mt-1 text-xs text-slate-500">potentially stale reads/s</p>
        </div>
        <div className="rounded-xl bg-emerald-50 p-4 text-center dark:bg-emerald-950/40">
          <p className="text-2xl font-bold text-emerald-600 dark:text-emerald-400">{freshAfterAck ? "0%" : "?"}</p>
          <p className="mt-1 text-xs text-slate-500">stale after ack (R=2, W=2, N=3)</p>
        </div>
      </div>
      <p className="mt-3 text-xs text-slate-500 dark:text-slate-400">
        The fix isn't "less lag" (you can't order the network to hurry): it's routing. Pin consistency-sensitive reads to the primary or a quorum; let the tolerant 90% read replicas with a lag bound (D.0's config table).
      </p>
    </Panel>
  );
}

/* ---------------- 5. Queue backpressure simulator ---------------- */
function BackpressureSim() {
  const [arrive, setArrive] = useState(120);
  const [service, setService] = useState(100);
  const [queueMax, setQueueMax] = useState(50);

  // Model (M/M/1-flavored, illustrative): utilization ρ = λ/μ. Queue grows
  // when ρ > 1. With a bounded queue, arrivals beyond capacity are rejected
  // (load shedding) instead of piling latency — the admission-control ladder.
  const rho = arrive / service;
  const rejectPct = Math.max(0, (arrive - service) / arrive) * 100;
  const waitP50 = rho < 1 ? 1 / (service - arrive) : queueMax / service;
  const mode = rho < 1 ? "draining" : arrive > service + queueMax ? "shedding" : "filling";

  return (
    <Panel title="Queue Backpressure & Load Shedding" tag="Illustrative model"
      note="ρ = arrival/service rate. Under 1, the queue drains; over 1, it grows without bound — unless you shed load. A bounded queue converts 'everything is slow' into 'some requests are fast, the excess is rejected fast' (labs x3 + d2).">
      <div className="grid grid-cols-[150px_1fr_90px] items-center gap-3 py-1.5 text-sm">
        <label htmlFor="ar" className="text-slate-600 dark:text-slate-300">Arrivals (req/s)</label>
        <input id="ar" type="range" min={10} max={300} step={5} value={arrive} onChange={(e) => setArrive(Number(e.target.value))} className="w-full" />
        <output className="text-right font-mono text-xs text-slate-500">{arrive}</output>
        <label htmlFor="sr" className="text-slate-600 dark:text-slate-300">Service rate (req/s)</label>
        <input id="sr" type="range" min={10} max={300} step={5} value={service} onChange={(e) => setService(Number(e.target.value))} className="w-full" />
        <output className="text-right font-mono text-xs text-slate-500">{service}</output>
        <label htmlFor="qm" className="text-slate-600 dark:text-slate-300">Queue capacity</label>
        <input id="qm" type="range" min={10} max={200} step={10} value={queueMax} onChange={(e) => setQueueMax(Number(e.target.value))} className="w-full" />
        <output className="text-right font-mono text-xs text-slate-500">{queueMax}</output>
      </div>
      <div className="mt-4 grid gap-3 sm:grid-cols-3">
        <div className={`rounded-xl p-4 text-center ${rho < 1 ? "bg-emerald-50 dark:bg-emerald-950/40" : "bg-amber-50 dark:bg-amber-950/40"}`}>
          <p className={`text-2xl font-bold ${rho < 1 ? "text-emerald-600 dark:text-emerald-400" : "text-amber-600 dark:text-amber-400"}`}>{rho.toFixed(2)}</p>
          <p className="mt-1 text-xs text-slate-500">utilization ρ ({mode})</p>
        </div>
        <div className="rounded-xl bg-rose-50 p-4 text-center dark:bg-rose-950/40">
          <p className="text-2xl font-bold text-rose-600 dark:text-rose-400">{rejectPct.toFixed(0)}%</p>
          <p className="mt-1 text-xs text-slate-500">shed when saturated</p>
        </div>
        <div className="rounded-xl bg-slate-50 p-4 text-center dark:bg-slate-800">
          <p className="text-2xl font-bold text-slate-900 dark:text-white">{rho < 1 ? `${waitP50.toFixed(2)}s` : "∞→shed"}</p>
          <p className="mt-1 text-xs text-slate-500">p50 wait (illustrative)</p>
        </div>
      </div>
      <p className="mt-3 text-xs text-slate-500 dark:text-slate-400">
        The design question is never "how do we avoid rejecting" — at ρ&gt;1 you must reject or die. It's <em>who</em> gets rejected (cheap early at the gateway), and what the client sees (a fast 503 with Retry-After, not a 30s timeout).
      </p>
    </Panel>
  );
}

/* ---------------- 6. Vector similarity explorer ---------------- */
const VECS: [string, number, number][] = [
  ["king", 0.95, 0.05], ["queen", 0.92, 0.12], ["man", 0.85, 0.02],
  ["woman", 0.88, 0.10], ["apple", 0.10, 0.90], ["banana", 0.12, 0.88],
  ["cherry", 0.08, 0.85], ["database", 0.55, 0.60], ["query", 0.50, 0.65],
];
function VectorSim() {
  const [qx, setQx] = useState(0.9);
  const [qy, setQy] = useState(0.1);
  const q = [qx, qy];
  const norm = (v: number[]) => Math.hypot(...v) || 1;
  const cos = (a: number[], b: number[]) =>
    (a[0] * b[0] + a[1] * b[1]) / (norm(a) * norm(b));
  const ranked = VECS.map(([w, x, y]) => ({ w, s: cos(q, [x, y]) }))
    .sort((a, b) => b.s - a.s);

  return (
    <Panel title="Vector Similarity Explorer" tag="Cosine similarity, 2-D"
      note="Ranking = cosine(query, doc). Drag the query point and watch the ranking flip: similarity is geometry, not magic. Real embeddings are 768–3072-D, but every property here — direction matters, magnitude doesn't; near-synonyms cluster — survives the jump (B.2, lab a5).">
      <div className="grid grid-cols-[150px_1fr_90px] items-center gap-3 py-1.5 text-sm">
        <label htmlFor="vx" className="text-slate-600 dark:text-slate-300">Query x</label>
        <input id="vx" type="range" min={-1} max={1} step={0.01} value={qx} onChange={(e) => setQx(Number(e.target.value))} className="w-full" />
        <output className="text-right font-mono text-xs text-slate-500">{qx.toFixed(2)}</output>
        <label htmlFor="vy" className="text-slate-600 dark:text-slate-300">Query y</label>
        <input id="vy" type="range" min={-1} max={1} step={0.01} value={qy} onChange={(e) => setQy(Number(e.target.value))} className="w-full" />
        <output className="text-right font-mono text-xs text-slate-500">{qy.toFixed(2)}</output>
      </div>
      <div className="mt-4 flex flex-wrap gap-2">
        {ranked.map((r, i) => (
          <span key={r.w} className={`rounded-lg px-2.5 py-1.5 text-xs font-medium ${i === 0 ? "bg-sky-600 text-white" : i < 3 ? "bg-sky-100 text-sky-700 dark:bg-sky-950 dark:text-sky-300" : "bg-slate-100 text-slate-500 dark:bg-slate-800 dark:text-slate-400"}`}>
            {i + 1}. {r.w} <span className="font-mono opacity-70">{r.s.toFixed(2)}</span>
          </span>
        ))}
      </div>
      <p className="mt-3 text-xs text-slate-500 dark:text-slate-400">
        Now set the query near <code>apple</code> then near <code>king</code>: each is a "topic." Hybrid retrieval (B.5) exists because this geometry misses vocabulary — "money back" never cosines near "refund" — and BM25 catches exactly that.
      </p>
    </Panel>
  );
}

/* ---------------- 7. Agent retry & recovery simulator ---------------- */
function AgentRetrySim() {
  const [flaky, setFlaky] = useState(40);
  const [maxRetry, setMaxRetry] = useState(3);
  const [jitter, setJitter] = useState(true);

  // Model: per-attempt success = 1 - flaky%. With up to maxRetry retries,
  // eventual success = 1 - flaky^(attempts). Jitter converts synchronized
  // retry storms into spread-out ones (0.4's lesson, quantified).
  const attempts = 1 + maxRetry;
  const pFailAll = Math.pow(flaky / 100, attempts);
  const pSuccess = (1 - pFailAll) * 100;
  const expectedCalls = Array.from({ length: attempts }, (_, i) =>
    Math.pow(flaky / 100, i)).reduce((a, b) => a + b, 0);
  const stormFactor = jitter ? 1 : Math.min(10, 1 + (flaky / 100) * attempts);

  return (
    <Panel title="Agent Retries, Backoff & Jitter" tag="Illustrative model"
      note="Each tool call succeeds with (1 − flakiness). Retries multiply eventual success: 1 − flaky^attempts. But retries also multiply load — expected calls per operation grows, and WITHOUT jitter, every failed call retries on the same clock: the synchronized storm (0.4, C.2's retry budget).">
      <div className="grid grid-cols-[150px_1fr_90px] items-center gap-3 py-1.5 text-sm">
        <label htmlFor="fk" className="text-slate-600 dark:text-slate-300">Tool flakiness (%)</label>
        <input id="fk" type="range" min={0} max={90} step={5} value={flaky} onChange={(e) => setFlaky(Number(e.target.value))} className="w-full" />
        <output className="text-right font-mono text-xs text-slate-500">{flaky}%</output>
        <label htmlFor="mr" className="text-slate-600 dark:text-slate-300">Max retries</label>
        <input id="mr" type="range" min={0} max={6} step={1} value={maxRetry} onChange={(e) => setMaxRetry(Number(e.target.value))} className="w-full" />
        <output className="text-right font-mono text-xs text-slate-500">{maxRetry}</output>
        <label htmlFor="jt" className="text-slate-600 dark:text-slate-300">Jitter</label>
        <button id="jt" role="switch" aria-checked={jitter} onClick={() => setJitter(!jitter)}
          className={`w-16 justify-self-start rounded-full px-1 py-0.5 text-xs font-medium ${jitter ? "bg-emerald-600 text-white" : "bg-slate-300 text-slate-700 dark:bg-slate-700 dark:text-slate-300"}`}>
          {jitter ? "ON" : "OFF"}
        </button>
        <output className="text-right font-mono text-xs text-slate-500">{jitter ? "spread" : "synced"}</output>
      </div>
      <div className="mt-4 grid gap-3 sm:grid-cols-3">
        <div className="rounded-xl bg-emerald-50 p-4 text-center dark:bg-emerald-950/40">
          <p className="text-2xl font-bold text-emerald-600 dark:text-emerald-400">{pSuccess.toFixed(1)}%</p>
          <p className="mt-1 text-xs text-slate-500">eventual success</p>
        </div>
        <div className="rounded-xl bg-amber-50 p-4 text-center dark:bg-amber-950/40">
          <p className="text-2xl font-bold text-amber-600 dark:text-amber-400">{expectedCalls.toFixed(2)}</p>
          <p className="mt-1 text-xs text-slate-500">expected calls / op</p>
        </div>
        <div className="rounded-xl bg-rose-50 p-4 text-center dark:bg-rose-950/40">
          <p className="text-2xl font-bold text-rose-600 dark:text-rose-400">×{stormFactor.toFixed(1)}</p>
          <p className="mt-1 text-xs text-slate-500">thundering-herd factor</p>
        </div>
      </div>
      <p className="mt-3 text-xs text-slate-500 dark:text-slate-400">
        Diminishing returns are the lesson: at 40% flaky, retry #3 buys ~2.6 points; retry #6 buys ~0.1 — while expected load keeps climbing. Pair retries with a circuit breaker (C.2) so a hard-down tool stops costing calls at all.
      </p>
    </Panel>
  );
}


/* ---------------- 8. Cache hit-rate simulator ---------------- */
function CacheSim() {
  const [size, setSize] = useState(20);
  const [skew, setSkew] = useState(70);
  const [hotKeys, setHotKeys] = useState(10);

  // Model: a Zipf-flavored working set. `hotKeys`% of keys draw `skew`% of the
  // traffic. Hit rate = traffic drawn by whatever fits in the cache. With the
  // hot set cached: hit ≈ skew%. With a cache too small for the hot set, hit
  // collapses toward uniform (size/100).
  const hotFit = Math.min(1, size / Math.max(1, hotKeys));
  const hitPct = skew * hotFit + (100 - skew) * (Math.max(0, size - hotKeys) / Math.max(1, 100 - hotKeys));
  const originLoad = 100 - hitPct;

  return (
    <Panel title="Cache Hit Rate & Origin Load" tag="Illustrative model (Zipf-flavored)"
      note="Real traffic is skewed: a small hot set draws most requests. Hit rate ≈ the hot traffic share you can fit — not cache_size/keys. The miss storm on key change is the risk the model hides (D.1's hot-key ladder).">
      <div className="grid grid-cols-[150px_1fr_90px] items-center gap-3 py-1.5 text-sm">
        <label htmlFor="cs" className="text-slate-600 dark:text-slate-300">Cache size (% of keys)</label>
        <input id="cs" type="range" min={1} max={100} step={1} value={size} onChange={(e) => setSize(Number(e.target.value))} className="w-full" />
        <output className="text-right font-mono text-xs text-slate-500">{size}%</output>
        <label htmlFor="sk" className="text-slate-600 dark:text-slate-300">Traffic to hot set (%)</label>
        <input id="sk" type="range" min={10} max={99} step={1} value={skew} onChange={(e) => setSkew(Number(e.target.value))} className="w-full" />
        <output className="text-right font-mono text-xs text-slate-500">{skew}%</output>
        <label htmlFor="hk" className="text-slate-600 dark:text-slate-300">Hot set size (% of keys)</label>
        <input id="hk" type="range" min={1} max={50} step={1} value={hotKeys} onChange={(e) => setHotKeys(Number(e.target.value))} className="w-full" />
        <output className="text-right font-mono text-xs text-slate-500">{hotKeys}%</output>
      </div>
      <div className="mt-4 grid gap-3 sm:grid-cols-3">
        <div className="rounded-xl bg-emerald-50 p-4 text-center dark:bg-emerald-950/40">
          <p className="text-2xl font-bold text-emerald-600 dark:text-emerald-400">{hitPct.toFixed(0)}%</p>
          <p className="mt-1 text-xs text-slate-500">hit rate</p>
        </div>
        <div className="rounded-xl bg-slate-50 p-4 text-center dark:bg-slate-800">
          <p className="text-2xl font-bold text-slate-900 dark:text-white">{originLoad.toFixed(0)}%</p>
          <p className="mt-1 text-xs text-slate-500">origin load remaining</p>
        </div>
        <div className="rounded-xl bg-sky-50 p-4 text-center dark:bg-sky-950/40">
          <p className="text-2xl font-bold text-sky-600 dark:text-sky-400">{hotFit >= 1 ? "fits" : `${Math.round(hotFit * 100)}%`}</p>
          <p className="mt-1 text-xs text-slate-500">hot set cached</p>
        </div>
      </div>
      <p className="mt-3 text-xs text-slate-500 dark:text-slate-400">
        Shrink the cache below the hot-set size and watch hit rate collapse non-linearly: half a hot set is not half the hits. That cliff is why cache sizing debates are working-set debates (0.3, X.2).
      </p>
    </Panel>
  );
}

/* ---------------- 9. Capacity estimator ---------------- */
function CapacitySim() {
  const [rps, setRps] = useState(200);
  const [p95Ms, setP95Ms] = useState(300);
  const [replicas, setReplicas] = useState(4);
  const [vcpu, setVcpu] = useState(4);

  // Little's Law, the honest core: L = λW. Concurrent in-flight requests =
  // arrival rate × latency. Each request occupies one execution slot; slots
  // come from replicas × vCPU × (small per-core concurrency factor 1.5).
  const inflight = rps * (p95Ms / 1000);
  const slots = replicas * vcpu * 1.5;
  const utilization = inflight / slots;
  const headroom = Math.max(0, slots - inflight);

  return (
    <Panel title="Capacity Estimator — Little's Law" tag="Illustrative model"
      note="In-flight requests = rate × latency (Little's Law: L = λW). Each occupies a slot; slots = replicas × vCPU × a small concurrency factor. At utilization > 1 you're queueing; at > 1 with tail amplification you're dying (0.4's percentile math).">
      <div className="grid grid-cols-[150px_1fr_90px] items-center gap-3 py-1.5 text-sm">
        <label htmlFor="cr" className="text-slate-600 dark:text-slate-300">Requests / sec</label>
        <input id="cr" type="range" min={10} max={2000} step={10} value={rps} onChange={(e) => setRps(Number(e.target.value))} className="w-full" />
        <output className="text-right font-mono text-xs text-slate-500">{rps}</output>
        <label htmlFor="cl" className="text-slate-600 dark:text-slate-300">p95 latency (ms)</label>
        <input id="cl" type="range" min={20} max={2000} step={10} value={p95Ms} onChange={(e) => setP95Ms(Number(e.target.value))} className="w-full" />
        <output className="text-right font-mono text-xs text-slate-500">{p95Ms}ms</output>
        <label htmlFor="rp" className="text-slate-600 dark:text-slate-300">Replicas</label>
        <input id="rp" type="range" min={1} max={64} step={1} value={replicas} onChange={(e) => setReplicas(Number(e.target.value))} className="w-full" />
        <output className="text-right font-mono text-xs text-slate-500">{replicas}</output>
        <label htmlFor="vc" className="text-slate-600 dark:text-slate-300">vCPU / replica</label>
        <input id="vc" type="range" min={1} max={32} step={1} value={vcpu} onChange={(e) => setVcpu(Number(e.target.value))} className="w-full" />
        <output className="text-right font-mono text-xs text-slate-500">{vcpu}</output>
      </div>
      <div className="mt-4 grid gap-3 sm:grid-cols-3">
        <div className="rounded-xl bg-slate-50 p-4 text-center dark:bg-slate-800">
          <p className="text-2xl font-bold text-slate-900 dark:text-white">{Math.round(inflight)}</p>
          <p className="mt-1 text-xs text-slate-500">requests in flight</p>
        </div>
        <div className={`rounded-xl p-4 text-center ${utilization < 0.7 ? "bg-emerald-50 dark:bg-emerald-950/40" : utilization <= 1 ? "bg-amber-50 dark:bg-amber-950/40" : "bg-rose-50 dark:bg-rose-950/40"}`}>
          <p className={`text-2xl font-bold ${utilization < 0.7 ? "text-emerald-600 dark:text-emerald-400" : utilization <= 1 ? "text-amber-600 dark:text-amber-400" : "text-rose-600 dark:text-rose-400"}`}>{(utilization * 100).toFixed(0)}%</p>
          <p className="mt-1 text-xs text-slate-500">slot utilization</p>
        </div>
        <div className="rounded-xl bg-sky-50 p-4 text-center dark:bg-sky-950/40">
          <p className="text-2xl font-bold text-sky-600 dark:text-sky-400">{Math.round(headroom)}</p>
          <p className="mt-1 text-xs text-slate-500">headroom (slots free)</p>
        </div>
      </div>
      <p className="mt-3 text-xs text-slate-500 dark:text-slate-400">
        Two honest caveats: the 1.5 concurrency factor is an assumption — measure yours; and p95 × rate counts the tail, so a latency regression IS a capacity incident (X.4's cost and 0.4's percentiles, one dial).
      </p>
    </Panel>
  );
}

/* ---------------- 10. Latency budget splitter ---------------- */
function LatencyBudgetSim() {
  const [budget, setBudget] = useState(800);
  const [retrieval, setRetrieval] = useState(120);
  const [rerank, setRerank] = useState(40);
  const [llmTtft, setLlmTtft] = useState(300);
  const [llmGen, setLlmGen] = useState(200);

  // A RAG answer's latency = retrieval + rerank + TTFT + (tokens × per-token).
  // The budget bar shows what dominates — and what to cut when over.
  const total = retrieval + rerank + llmTtft + llmGen;
  const over = total > budget;
  const parts = [
    ["Retrieval", retrieval, "bg-sky-500"],
    ["Rerank", rerank, "bg-violet-500"],
    ["LLM first token", llmTtft, "bg-amber-500"],
    ["LLM generation", llmGen, "bg-rose-500"],
  ] as const;

  return (
    <Panel title="Latency Budget — RAG Answer" tag="Illustrative model"
      note="total = retrieval + rerank + time-to-first-token + generation. Every ms is spent somewhere; the bar shows where. When you're over budget, the color that dominates is the component you negotiate with (B.5's k, the model tier, streaming).">
      <div className="grid grid-cols-[150px_1fr_90px] items-center gap-3 py-1.5 text-sm">
        <label htmlFor="bd" className="text-slate-600 dark:text-slate-300">Budget (ms)</label>
        <input id="bd" type="range" min={200} max={3000} step={50} value={budget} onChange={(e) => setBudget(Number(e.target.value))} className="w-full" />
        <output className="text-right font-mono text-xs text-slate-500">{budget}ms</output>
        {([["rt", "Retrieval (ms)", retrieval, setRetrieval], ["rr", "Rerank k docs (ms)", rerank, setRerank], ["tt", "LLM TTFT (ms)", llmTtft, setLlmTtft], ["lg", "Generation (ms)", llmGen, setLlmGen]] as const).map(([id, label, val, set]) => (
          <React.Fragment key={id}>
            <label htmlFor={id} className="text-slate-600 dark:text-slate-300">{label}</label>
            <input id={id} type="range" min={0} max={1500} step={10} value={val} onChange={(e) => set(Number(e.target.value))} className="w-full" />
            <output className="text-right font-mono text-xs text-slate-500">{val}ms</output>
          </React.Fragment>
        ))}
      </div>
      <div className="mt-4">
        <div className="flex h-8 w-full overflow-hidden rounded-lg" role="img" aria-label={`Latency split: ${parts.map(([n, v]) => `${n} ${v}ms`).join(", ")}`}>
          {parts.map(([name, val, color]) => (
            <div key={name} className={color} style={{ width: `${(val / Math.max(1, total)) * 100}%` }} title={`${name}: ${val}ms`} />
          ))}
        </div>
        <div className="mt-2 flex flex-wrap gap-x-4 gap-y-1 text-xs text-slate-500">
          {parts.map(([name, val, color]) => (
            <span key={name} className="flex items-center gap-1.5">
              <span className={`inline-block h-2.5 w-2.5 rounded-full ${color}`} />{name} {val}ms
            </span>
          ))}
        </div>
      </div>
      <div className="mt-4 grid gap-3 sm:grid-cols-2">
        <div className={`rounded-xl p-4 text-center ${over ? "bg-rose-50 dark:bg-rose-950/40" : "bg-emerald-50 dark:bg-emerald-950/40"}`}>
          <p className={`text-2xl font-bold ${over ? "text-rose-600 dark:text-rose-400" : "text-emerald-600 dark:text-emerald-400"}`}>{total}ms</p>
          <p className="mt-1 text-xs text-slate-500">total vs {budget}ms budget</p>
        </div>
        <div className="rounded-xl bg-slate-50 p-4 text-center dark:bg-slate-800">
          <p className="text-2xl font-bold text-slate-900 dark:text-white">{over ? `−${total - budget}` : `+${budget - total}`}ms</p>
          <p className="mt-1 text-xs text-slate-500">{over ? "over — cut the dominant block" : "headroom"}</p>
        </div>
      </div>
      <p className="mt-3 text-xs text-slate-500 dark:text-slate-400">
        The classic save: stream the generation. TTFT stays, but generation overlaps with the user reading — the perceived budget grows without touching the model (B.2's streaming, S.5's design).
      </p>
    </Panel>
  );
}

export function PlaygroundView() {
  const [tab, setTab] = useState("rag");
  const TABS: [string, string][] = [
    ["rag", "RAG retrieval"], ["cost", "Token & cost"], ["batch", "Batching"],
    ["replag", "Replication lag"], ["backpressure", "Backpressure"], ["vector", "Vector similarity"],
    ["retry", "Agent retries"], ["cache", "Cache hits"], ["capacity", "Capacity"], ["latency", "Latency budget"],
  ];
  return (
    <div className="mx-auto max-w-4xl px-4 py-10 sm:px-6">
      <h1 className="text-3xl font-bold tracking-tight">The Playground</h1>
      <p className="mt-2 max-w-2xl text-slate-500 dark:text-slate-400">
        Interactive engineering visualizers — adjust the inputs, watch the trade-offs move. All ten run entirely in
        your browser on simplified, explained models. <strong>Illustrative simulations, not production benchmarks.</strong>
      </p>
      <div role="tablist" aria-label="Playground simulations"
        className="mt-6 flex flex-wrap gap-1.5 rounded-xl border border-slate-200 p-1 dark:border-slate-800">
        {TABS.map(([id, label]) => (
          <button key={id} role="tab" aria-selected={tab === id} onClick={() => setTab(id)}
            className={`rounded-lg px-3 py-2 text-sm font-medium ${tab === id ? "bg-sky-600 text-white" : "text-slate-600 hover:text-sky-600 dark:text-slate-300"}`}>
            {label}
          </button>
        ))}
      </div>
      <div className="mt-6">
        {tab === "rag" && <RagViz />}
        {tab === "cost" && <CostCalc />}
        {tab === "batch" && <BatchingSim />}
        {tab === "replag" && <ReplicationSim />}
        {tab === "backpressure" && <BackpressureSim />}
        {tab === "vector" && <VectorSim />}
        {tab === "retry" && <AgentRetrySim />}
        {tab === "cache" && <CacheSim />}
        {tab === "capacity" && <CapacitySim />}
        {tab === "latency" && <LatencyBudgetSim />}
      </div>
      <p className="mt-8 rounded-xl border border-slate-200 bg-slate-50 p-4 text-xs text-slate-500 dark:border-slate-800 dark:bg-slate-900 dark:text-slate-400">
        Every model above states its assumptions in its note — they are teaching simplifications, not benchmarks.
        The executable, measured versions of these ideas live in <code>labs/code/</code> (tested, seeded) and the
        measured numbers in the labs&apos; REPRO blocks.
      </p>
    </div>
  );
}
