# Case Study: A Voice Assistant

*The streaming speech pipeline with a latency budget: ASR partials → incremental translation-of-intent → barge-in and TTS (builds on mock 9/14).*

> **What this layer is:** original educational reference architectures — not claims about any real company's infrastructure. Publicly documented facts (when cited) are separated from proposed designs. Numbers marked **[illustrative]** are derived, not measured; derive your own from your constraints. The interview *walkthrough* of the same system lives in `interview-prep/mock-interviews/`; this page is the **build view**.

## 1. Requirements and assumptions

**Functional:** live conversation: streaming ASR, intent + RAG answer, TTS with a natural voice; barge-in (user interrupts, system stops); 'what did you say' transcript recall.
**Non-functional:** response onset <1.2s p50 from end-of-utterance [heuristic band]; turn-taking feels human; works on 4G.
**Scale [illustrative]:** 20K concurrent calls, 50% peak-hour concurrency on 1 GPU per ~30 streams [illustrative sizing].

## 2. Traffic, latency, and cost budgets

Budget: VAD+ASR partial ~300ms → NLU+answer 300-500ms → TTS onset ~200ms → network 100-200ms ≈ 0.9-1.2s p50; the p95 story is the honest one (the degraded-mode ladder from x3, in audio form). Barge-in is a first-class mode, not an interrupt hack: TTS stops within 150ms of user speech.

## 3. Architecture

```mermaid
graph LR
    MIC[Audio in] --> VAD[Voice activity detect]
    VAD --> ASR[Streaming ASR partials]
    ASR -->|stable prefix| NL[Intent + answer gen]
    NL --> TTS[TTS streaming]
    TTS --> SPK[Audio out]
    VAD -->|user speech| BAR[Barge-in: stop TTS, flush]
    NL --> CTX[(Session context + transcript)]

```

ASR emits partials; the language layer consumes *stable prefixes* (words that stopped changing) — re-translation churn is hidden by answering on stability, not on finality. The session context holds the running transcript — 'what did you say' is a lookup, not magic.

## 4. APIs and data model

WebRTC/phone-trunk in; internal: `POST /v1/voice/sessions` (returns session + audio endpoints); SSE out for partials; `POST /v1/voice/sessions/{id}/barge-in` for the client-side detector as a backstop.

Session store (transcript, intent states, TTS marks) with 24h TTL; audio never persisted post-session by default (retention is opt-in per jurisdiction — the privacy ladder from Q-CC-11).

## 5. Model/LLM lifecycle and evaluation

Eval is the two-tier again, in audio: word-error-rate on a standing ASU set + answer-faithfulness on the NLU side; live turn-taking gets a human-grade panel monthly (the metric that can't be automated honestly — say so).

## 6. Failure handling

ASR degraded → 'please type' fallback UI. TTS engine down → cached standard-voice responses for top intents (the degradation ladder, spoken). Barge-in misses are logged and sampled — the UX bug you can't see in dashboards.

## 7. Deployment and operations

GPU pools per stage (ASR/TTS sized separately — a8's capacity lesson); regional deployment for the 100-200ms network budget; sessions are stateless workers + session store.

## 8. Engineering trade-offs (the honest list)

(1) **Cloud ASR/TTS vs on-device:** on-device first-stage (wake word, VAD) always; full on-device is a 2-year bet, keep the cloud path. (2) **Text-planning TTS vs end-to-end speech models:** text-planning at v1 — debuggability (the transcript IS the debug surface) beats the quality delta. (3) **Persist transcripts by default vs opt-in:** opt-in — trust beats features in voice.
