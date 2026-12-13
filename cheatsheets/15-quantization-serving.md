# 15 — Quantization & Serving Efficiency

*The card for "make it cheaper/faster without retraining": what quantization actually does, when it's safe, the numbers to quote, and the ladder from FP16 to INT4. Anchored in Lab x2's serving work; the interview line is in the last row.*

## The one-sentence version

Quantization shrinks a model's weights (and optionally activations) from 16-bit floats to 8-bit (or 4-bit) integers — cutting memory roughly 2–4x and often *changing quality less than people fear*, which is why it's the first lever production teams pull before any retraining.

## Why it works at all

Neural network weights turn out to be *over-reserved*: the information they carry survives far coarser grids than FP16. An INT8 weight stores 256 levels instead of 65,536 — the model's output distribution moves a little, rarely enough to matter *if* you validate. That "if" is the whole professional discipline: quantization is safe **measured, not assumed** (Lab x2's golden-set check before/after is the pattern; your eval gate decides, not a blog post).

## The ladder (memory per ~7B model)

| Precision | Bytes/weight | ~Memory | Notes |
|---|---|---|---|
| FP32 | 4 | ~28 GB | training; nobody serves this |
| FP16/BF16 | 2 | ~14 GB | the serving default |
| INT8 (W8A8) | 1 | ~7 GB | usually needs calibration data |
| INT4 (NF4/GPTQ-class) | 0.5 | ~3.5 GB | the laptop-class tier; quality gap grows |

Memory is the binding constraint (a 7B model doesn't fit on one 16GB card at FP16 but does at INT8) — and memory *is* throughput: smaller weights mean more concurrent requests per GPU, which is the economics row below.

## The three mechanisms (name all three in an interview)

1. **Post-training quantization (PTQ)** — convert a trained model; minutes, no retraining. The default. Quality drop evaluated on your golden set.
2. **Quantization-aware training (QAT)** — train with fake-quant ops so the model *learns around* the coarseness. Better quality at 4-bit, costs a training run. The "we measured PTQ losing 3 points and couldn't ship it" story.
3. **Mixed precision / per-layer** — quantize the layers that survive it, keep sensitive layers (norms, first/last) in FP16. Most production deployments are quietly this.

## The numbers to carry (from Lab x2's shape of results)

- **Throughput gain at fixed hardware: roughly 1.5–2.5x** moving FP16→INT8 — because the win is memory bandwidth (weights move through the GPU faster), not just model size.
- **Latency (small batch): often *flat*** — a single request doesn't saturate bandwidth, so don't promise latency wins; promise *concurrency* wins. (This distinction is a senior tell.)
- **Quality: expect <1 point on standard evals at INT8 for decoder LLMs; INT4 is where it becomes corpus-dependent** — retrieval-style tasks degrade less than open-ended generation. Your eval, your corpus, your call.
- **The calibration cost:** W8A8 needs a few hundred representative prompts to set activation ranges — cheap, but a *pipeline step* someone must own.

## Failure modes

| Failure | Looks like | Fix |
|---|---|---|
| Silent quality drop | evals pass, production complaints rise — the drop concentrated in a slice | golden set includes the *slices* you ship to, not just the average |
| Outlier activations | INT8 fine until one prompt's activations clip; garbage output | per-channel scales / keep-norms-in-FP16 (mixed precision) |
| Hardware mismatch | quantized model slower on some cards (kernel support varies) | benchmark on the *deployment* GPU, not a laptop (Lab x3's load test on the real target) |
| "Free" claims | vendor says quantization is free; quality table absent | the eval-gate question: "what did YOUR golden set say?" |

## Cost economics (one row)

INT4 on CPU-class hardware vs FP16 on an A100-class GPU: the hardware bill drops an order of magnitude; the quality bill is the eval you must run. For high-volume, narrow tasks (classification, extraction, routing-tier generation — Lab b6's 70% down-tier traffic), that trade is usually a *slam dunk*; for frontier-facing chat, teams keep FP16/BF16 and spend elsewhere. Quantization is a **tier lever**, not a religion.

## Interview lines

- "Quantization buys memory, which buys concurrency, which buys cost-per-request — latency is usually flat and saying so is a credibility move."
- "The eval gate decides the precision, not the blog post: same golden set, same judge, before and after — Lab x2's pattern."
- "The ladder is PTQ → mixed → QAT: spend training only when the measured gap forces it."

**Grounding:** Lab x2 (serving), Lab b6 (routing tiers), Lab x3 (load testing), the coverage matrix's GenAI rows.
