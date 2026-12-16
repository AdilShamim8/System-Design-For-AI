"""Tests for labs/code/tokenizer — B.9's BPE from scratch.

Verifies the algorithm's actual behavior:
  * merges are learned in frequency order and applied greedily
  * frequent words compress (the corpus's common words become 1-2 tokens)
  * unseen words over the seen alphabet decompose instead of going OOV
  * subword tokenization matches BM25-relevant morphology (run/running/runs)
  * deterministic: same corpus, same merges
"""
import sys, os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "labs", "code"))

from tokenizer.run import BPE, DEMO_CORPUS, run  # noqa: E402


def test_frequent_word_compresses_to_few_tokens():
    """After training, the corpus's most frequent words are 1-2 tokens
    (here: whole-word + </w>), not character soup."""
    bpe = BPE().train(DEMO_CORPUS, num_merges=120)
    for w in ["the", "retrain", "retrieval", "documents"]:
        toks = bpe.encode_word(w)
        assert len(toks) <= 2, f"'{w}' -> {toks} (expected <= 2 after training)"


def test_unseen_word_decomposes_not_oov():
    """A word never in the corpus still encodes to pieces of the seen
    alphabet — no <UNK>, the dilemma's whole point."""
    bpe = BPE().train(DEMO_CORPUS, num_merges=120)
    toks = bpe.encode_word("unfriendable")
    assert 1 < len(toks) <= 10          # decomposed, not one blob, not OOV
    assert all(isinstance(t, str) for t in toks)


def test_morphological_sharing():
    """run/running/runs share subwords — why subword BM25 rescues morphological
    mismatch ('running' matches 'runs' on 'run')."""
    bpe = BPE().train(DEMO_CORPUS, num_merges=60)
    r = set(bpe.encode_word("running"))
    rs = set(bpe.encode_word("runs"))
    shared = r & rs - {"</w>"}
    assert shared, f"no shared subwords: {r} vs {rs}"


def test_merge_order_is_frequency_greedy():
    """The first learned merge must involve high-frequency pairs from the
    corpus (here 'the' pieces or </w> joins), not something rare."""
    bpe = BPE().train(["low low low lower", "newest newest"], num_merges=5)
    first = bpe.merges[0]
    assert first in {("l", "o"), ("o", "w"), ("n", "e"), ("e", "w")}, f"first merge: {first}"


def test_deterministic_training():
    a = BPE().train(DEMO_CORPUS, num_merges=80)
    b = BPE().train(DEMO_CORPUS, num_merges=80)
    assert a.merges == b.merges
    assert a.encode("the retrieval pipeline") == b.encode("the retrieval pipeline")


def test_count_is_the_cost_primitive():
    """B.0/X.4's arithmetic: count() = len(encode()) — the number the bill uses."""
    bpe = BPE().train(DEMO_CORPUS, num_merges=120)
    s = "the model was retrained on fresh labels"
    assert bpe.count(s) == len(bpe.encode(s))
    assert bpe.count(s) > 0


def test_run_artifact_shape():
    art = run()
    for k in ["merges_learned", "vocab_size", "encodings", "heldout", "cost_demo"]:
        assert k in art
    assert art["merges_learned"] == 120
    assert art["heldout"]["bpe_unencodable"] == ["4", "xyz12345"]  # unseen SYMBOLS only
