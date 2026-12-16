"""tokenizer — B.9's byte-pair encoding, from scratch, in ~100 readable lines.

Implements the Sennrich et al. (2016) subword algorithm:
  train: iteratively merge the most frequent adjacent symbol pair
  encode: apply the learned merges greedily in training order
  count: tokens per text (the cost/token-budget primitive from B.0/X.4)

Deterministic (ties broken by pair order). Runtime on the bundled corpus: <2s.
"""
from __future__ import annotations

import json
import re
from collections import Counter


# ---------------------------------------------------------------------------
# Training
# ---------------------------------------------------------------------------

def _word_freqs(corpus: list[str]) -> Counter:
    """Split text into words with an end-of-word marker. Simple whitespace+
    punctuation tokenizer — good enough to demonstrate the algorithm."""
    freqs: Counter = Counter()
    for line in corpus:
        for w in re.findall(r"\w+", line.lower()):
            freqs[w] += 1
    return freqs


def _pair_counts(vocab: dict[tuple[str, ...], int]) -> Counter:
    pairs: Counter = Counter()
    for syms, freq in vocab.items():
        for a, b in zip(syms, syms[1:]):
            pairs[(a, b)] += freq
    return pairs


def _apply_merge(vocab: dict[tuple[str, ...], int], pair: tuple[str, str]) -> dict[tuple[str, ...], int]:
    merged = pair[0] + pair[1]
    out: dict[tuple[str, ...], int] = {}
    for syms, freq in vocab.items():
        s = list(syms)
        res: list[str] = []
        i = 0
        while i < len(s):
            if i < len(s) - 1 and (s[i], s[i + 1]) == pair:
                res.append(merged)
                i += 2
            else:
                res.append(s[i])
                i += 1
        key = tuple(res)
        out[key] = out.get(key, 0) + freq
    return out


class BPE:
    def __init__(self) -> None:
        self.merges: list[tuple[str, str]] = []
        self.vocab: set[str] = set()

    def train(self, corpus: list[str], num_merges: int = 200) -> "BPE":
        wf = _word_freqs(corpus)
        vocab = {tuple(list(w) + ["</w>"]): f for w, f in wf.items()}
        for _ in range(num_merges):
            pairs = _pair_counts(vocab)
            if not pairs:
                break
            best = max(pairs.items(), key=lambda kv: (kv[1], kv[0]))[0]  # deterministic tie-break
            self.merges.append(best)
            vocab = _apply_merge(vocab, best)
        self.vocab = {s for syms in vocab for s in syms}
        return self

    # ------------------------------------------------------------------
    # Encoding
    # ------------------------------------------------------------------

    def encode_word(self, word: str) -> list[str]:
        syms = list(word.lower()) + ["</w>"]
        for pair in self.merges:  # greedy, in training order
            i = 0
            while i < len(syms) - 1:
                if (syms[i], syms[i + 1]) == pair:
                    syms[i:i + 2] = [syms[i] + syms[i + 1]]
                else:
                    i += 1
            if len(syms) == 1:
                break
        return syms

    def encode(self, text: str) -> list[str]:
        return [t for w in re.findall(r"\w+", text.lower()) for t in self.encode_word(w)]

    def count(self, text: str) -> int:
        return len(self.encode(text))


# ---------------------------------------------------------------------------
# The comparison that motivates subwords (the chapter's dilemma, measured)
# ---------------------------------------------------------------------------

def oov_comparison(bpe: BPE, heldout: list[str]) -> dict:
    """Word-level OOV vs BPE OOV on held-out text: the number that decides
    the vocabulary dilemma. Any word over the SEEN alphabet decomposes;
    only genuinely unseen symbols (rare scripts, digits absent from training)
    stay OOV — which is why production tokenizers are byte-level."""
    words = {w for line in heldout for w in re.findall(r"\w+", line.lower())}
    bpe_oov = {w for w in words if any(s not in bpe.vocab for s in bpe.encode_word(w))}
    return {
        "heldout_words": len(words),
        "bpe_unencodable": sorted(bpe_oov),       # symbols unseen in training
        "why": "word-level BPE only merges seen symbols; byte-level BPE (GPT-2 onward) removes the gap",
        "sample_tokens": {w: bpe.encode_word(w) for w in sorted(words)[:6]},
    }


# ---------------------------------------------------------------------------
# run() — the executable demo
# ---------------------------------------------------------------------------

_CORPUS_LINES = """
the customer support ticket said the refund was late and the agent escalated the ticket
the search bar returned the top ten documents for the query about the embeddings index
retrieval augmented generation grounds the answer in the retrieved documents with citations
the vector index partitions the embeddings across shards and replicates each shard
the model was retrained on fresh labels after the drift monitor fired on monday morning
the budget for the token spend was exceeded because the prompts were long and the documents
agents call tools with contracts and the loop stops when the budget is gone and the tools fail
the checkpoint was written before the email was sent so the retry is safe and the email is one
the recommender retrained the model on the feedback from the clicks and the impressions
the latency of the retrieval was under the budget because the cache held the embeddings
""".strip().splitlines()
DEMO_CORPUS = _CORPUS_LINES * 25 + [
    "lower lowest newest widest wider funding funding funding",
] * 10


def run() -> dict:
    bpe = BPE().train(DEMO_CORPUS, num_merges=120)
    demo_words = ["retrain", "unfriendable", "checkpointed", "vectors", "xyzzy"]
    enc = {w: bpe.encode_word(w) for w in demo_words}
    heldout = ["the retrained model saw an unfriendly widest grok-4 part number xyz12345"]
    cmp = oov_comparison(bpe, heldout)
    # the cost primitive: same sentence, subword vs naive word-split
    sent = "the retrieval augmented generation pipeline grounds answers in documents"
    subword_tokens = len(bpe.encode(sent))
    word_tokens = len(re.findall(r"\w+", sent))
    return {
        "merges_learned": len(bpe.merges),
        "vocab_size": len(bpe.vocab),
        "encodings": enc,
        "heldout": cmp,
        "cost_demo": {"sentence": sent, "subword_tokens": subword_tokens,
                      "naive_word_tokens": word_tokens},
        "note": "frequent words compress to 1-2 tokens; unseen words decompose instead of OOV",
    }


if __name__ == "__main__":
    print(json.dumps(run(), indent=1))
