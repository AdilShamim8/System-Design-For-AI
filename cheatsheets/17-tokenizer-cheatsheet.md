# 17 — Tokenization & BPE (B.9 in one page)

## The dilemma BPE solves

| Tokenize by | OOV | Vocab | Cost |
|---|---|---|---|
| word | everything unseen | huge (1M+) | embedding matrix explodes |
| character | never | tiny | sequence length explodes; spelling over meaning |
| **subword (BPE)** | never (over seen alphabet) | a dial (30–200k) | frequent words whole, rare words decompose |

## The algorithm (all of it)

**Train:** count adjacent symbol pairs over the corpus → merge the most frequent → repeat N times. N merges + byte alphabet = vocab size. **Encode:** apply merges greedily in training order. No neural network — just greedy frequency counting.

## The wild-split explanations

- "Str awberry": those pieces were frequent independently; no merge ever joined them.
- Leading space matters: " the" ≠ "the" (different token IDs) — prompt templates are whitespace-picky.
- Numbers: no place-value concept; "1234" ≠ "123"+"5" splits. Arithmetic pain is partly a tokenizer artifact.
- Multilingual: merges follow the training corpus's language mix — underrepresented languages pay 2–4× characters/token ⇒ same sentence costs 2–4× the money. **Tokenizer choice is an equity decision.**

## Where it bites system design

- **Cost:** token counts are the bill; "4 chars/token" is an English average, not a law.
- **Context budget:** chunking (lab b3) inherits tokenizer behavior — code/tables ≠ prose.
- **Caching:** prompt-cache hits need token-identical prefixes.
- **Retrieval:** subword BM25 rescues morphology (running↔runs share "run").
- **Security:** token-boundary confusion is an injection vector — filter on text, not token counts.

## The one-liners

- "BPE = greedy frequency-counting: merge the most frequent pair, N times."
- "Frequent words stay whole; unseen words decompose instead of going OOV — that's the whole point."
- "Word-level BPE's one gap: unseen SYMBOLS (digits it never saw); byte-level BPE (GPT-2+) closes it."

Cross-links: B.0 (economics) · B.9 (the chapter) · labs/code/tokenizer (40-line BPE, 7 tests).
