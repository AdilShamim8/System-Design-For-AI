---
chapter_id: "B.9"
title: "Teaching the Model to Spell: BPE Tokenization from Scratch"
topic: "Why LLMs see 'tok en s' — the subword algorithm under every bill you pay"
track: genai
bloom_stage: ["understand", "apply", "analyze", "evaluate", "create"]
est_read_minutes: 20
prerequisites: ["B.0"]
teaching_goal: "Implement byte-pair encoding from scratch, explain why subword vocabularies solve the OOV-vs-vocabulary-size dilemma, and connect tokenizer choices to cost, context budget, and multilingual fairness."
primary_diagram: "diagrams/02-rag-reference.md"
status: stable
last_updated: 2026-12-16
---

# B.9 — Teaching the Model to Spell: BPE Tokenization from Scratch

[B.0](B.0-the-tale-of-the-tokens.md) taught token *economics*: a token ≈ 4 characters of English, context windows are token budgets, and your bill arrives in tokens. This chapter opens the black box one level deeper: **what algorithm decides where those token boundaries fall, and why does it split that way?** The answer — byte-pair encoding (BPE) and its relatives — is the single most load-bearing piece of pre-model machinery in the entire GenAI stack, and it's small enough to implement in 40 lines.

*(Concept lineage: BPE for NLP comes from Sennrich et al., "Neural Machine Translation of Rare Words with Subword Units" (2016, free arXiv paper, cited in our registry); foundation-model tokenizer practice is surveyed in ch. 2 of* AI Engineering *(Huyen). The implementation and examples below are ours.)*

## The dilemma that forces subwords

Suppose you tokenize by *word*. Vocabulary problem #1: every unseen word ("Grok-4", "unfriendable", a customer's part number) is **OOV** — out of vocabulary — and becomes a useless `<UNK>`. Problem #2: keep a word-vocab big enough to be safe (say 1M words) and the embedding matrix (1M × hidden dim) eats your parameter budget before you've trained anything.

Tokenize by *character*? No OOV ever, tiny vocab — but now "the" is three tokens, a sentence is a hundred, and the model spends its capacity re-learning spelling instead of meaning. Sequence length explodes; attention cost grows quadratically.

**Subword tokenization** is the escape: frequent words stay whole ("the", "because"), rare words decompose into reusable pieces ("unfriendable" → "un" + "friend" + "able"). Vocabulary size becomes a *dial* (typically 30k–200k for LLMs `[heuristic]`), OOV becomes structurally impossible (any byte sequence has a decomposition), and frequent-meaningful units are preserved. BPE is the simplest algorithm that lands at a good point on that dial.

## BPE in one paragraph, then in code

**Training:** start with every word split into characters. Count all *adjacent pairs*. Merge the most frequent pair into one unit. Update the corpus, recount, merge again. Stop after N merges — N plus your byte alphabet *is* your vocabulary size. **Encoding:** apply the learned merges greedily in the order they were learned.

That's it. The algorithm has no neural network, no embeddings — just greedy frequency counting. Its intelligence is entirely statistical: "these two pieces travel together often."

```python
# labs/code/tokenizer/run.py — the full training loop (simplified)
def train_bpe(corpus: list[str], num_merges: int) -> list[tuple[str, str]]:
    # words as symbol sequences, with word frequencies
    vocab = {}
    for w in corpus:
        syms = tuple(list(w) + ["</w>"])          # end-of-word marker
        vocab[syms] = vocab.get(syms, 0) + 1
    merges = []
    for _ in range(num_merges):
        pairs = Counter()
        for syms, freq in vocab.items():
            for a, b in zip(syms, syms[1:]):
                pairs[(a, b)] += freq              # count pairs, weighted by word freq
        if not pairs:
            break
        best = max(pairs, key=pairs.get)           # most frequent pair
        merges.append(best)
        new_vocab = {}
        for syms, freq in vocab.items():
            s = list(syms); out = []; i = 0
            while i < len(s):                       # apply the merge everywhere
                if i < len(s) - 1 and (s[i], s[i+1]) == best:
                    out.append(s[i] + s[i+1]); i += 2
                else:
                    out.append(s[i]); i += 1
            new_vocab[tuple(out)] = new_vocab.get(tuple(out), 0) + freq
        vocab = new_vocab
    return merges
```

Trace it on a toy corpus (`low low lower lowest newest newest widest`) and watch it learn: `e+s` merges early (words end in -es), then `es+t`, then `n+e`, `ne+w`… After 10 merges you have productive suffixes — exactly the pieces that decompose *unseen* words. In the lab, you'll train on a few hundred KB of real text and watch a genuinely useful vocabulary emerge from counting.

## Why the weird splits you see in the wild

Now you can *explain* the artifacts instead of laughing at them:

- **" Strawberry" → "Str" + "aw" + "berry"**: those pieces were frequent in training data independently; no merge ever joined them. The model doesn't misspell because it "can't see letters" — it sees exactly these three units, and counting the r's is a real inference task over subwords.
- **The leading space matters.** Most tokenizers distinguish `" the"` (with space) from `"the"` — different tokens, different IDs. This is why prompt templates are picky about whitespace, and why `"hello world"` and `"hello  world"` (two spaces) can differ by more than one token.
- **Numbers split unpredictably.** BPE has no concept of place value: "1234" might be "123"+"4" while "1235" is "12"+"35". Arithmetic difficulty over token sequences is partly a *tokenizer* artifact — a fact that matters when you're prompt-engineering a calculation step.
- **Multilingual unfairness.** Merges are learned from the training corpus's language mix. English trained on ~4 characters/token can push a language underrepresented in that corpus to 8–15 characters/token `[heuristic]` — meaning the *same sentence* costs a non-English user 2–4× the tokens, the context space, and the money. Your tokenizer choice is an equity decision.

## Tokenizers in the system-design chair

- **Cost.** [X.4](../04-cross-cutting/X.4-the-bill-nobody-warned-you-about.md)'s metering starts at the tokenizer: you cannot estimate a bill without the exact tokenizer, because "4 characters per token" is an English average, not a law.
- **Context budget.** B.2's context window arithmetic — how many retrieved chunks fit — is decided in tokens, so chunking strategies (lab b3) inherit tokenizer behavior: code and tables tokenize differently than prose (more boundary symbols, shorter merges).
- **Retrieval.** BM25 over *subword* tokens rescues morphological mismatch ("running" → "run"+"ing" matches "runs" → "run"+"s") — one reason subword analyzers are the default in real search stacks.
- **Prompt caching.** [B.6](B.6-picking-the-brain-you-can-afford.md)'s cache economics depend on the *shared prefix being token-identical* — a tokenizer that merges differently after a one-character change (rare, but real) quietly breaks your cache hit rate.
- **Security.** Token-boundary confusion is a documented prompt-injection vector (splitting forbidden strings across tokens so they re-form after detokenization) — the sanitizer must run on *text*, not on token counts ([C.5](../03-agentic-system-design/C.5-the-guardrail-problem.md)).

## The five questions this chapter should have planted

1. What tokenizer does my model use, what's its vocabulary size, and what does *my* content actually tokenize to? (Measure it — the lab's `count()` is three lines.)
2. Which languages does my user base write in, and what's their characters-per-token penalty?
3. Where do my prompt templates assume whitespace that the tokenizer treats as significant?
4. Does any downstream logic (caching, dedupe, injection filters) silently depend on token boundaries?
5. If I fine-tuned a tokenizer on my domain (code? molecular strings? part numbers?), what would it save — and what would it break (embedding compat, cache sharing, eval comparability)?

---

**DO** — build it: [labs/code/tokenizer](../../labs/code/tokenizer/run.py) is the full 40-line BPE plus tests; the lab exercise trains it, measures OOV vs word-split on held-out text, and explains three real-world splits from your own sample.

**PERFORM** — Q-GEN (round-6 additions to the GenAI bank) ask you to estimate token counts by hand, explain a weird split, and defend a tokenizer decision for a multilingual product.

**REVIEW** — flashcards [GenAI decks](../../interview-prep/flashcards/); cheatsheet 17 compresses this chapter to one page.
