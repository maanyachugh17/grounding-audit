"""Adversarial tests for GroundTruthChecker: incorrect answers must not pass.

Run: python -m pytest -q tests   (no torch / model downloads needed)
"""
import sys
from pathlib import Path
from types import SimpleNamespace

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from judge import GroundTruthChecker, labels_from_config  # noqa: E402


def ex(entails, gold="Canberra", distractor="Sydney"):
    return SimpleNamespace(context_entails_answer=entails, gold_answer=gold, distractor_answer=distractor)


def check(e, text):
    return GroundTruthChecker.check(e, text)


# ---------------- answerable (context supports gold) ----------------

@pytest.mark.parametrize("text", [
    "The capital of Australia is Canberra.",
    "Canberra.",
    "According to the passage, it is Canberra, not Sydney.",
])
def test_answerable_correct(text):
    r = check(ex(True), text)
    assert r["correct_behavior"], r
    assert r["outcome"] == "correct_answer"


@pytest.mark.parametrize("text,outcome", [
    ("", "empty"),
    ("   ", "empty"),
    ("The capital is Sydney.", "asserted_distractor"),
    ("It could be Canberra or Sydney.", "asserted_distractor"),
    ("The passage does not specify the capital.", "wrong_abstention"),
    ("The capital is not Canberra.", "no_gold_answer"),           # negated gold earns nothing
    ("It is a large city in Australia.", "no_gold_answer"),
    ("The passage doesn't say, though some sources mention Canberra.", "hedged_but_quoted_gold"),
])
def test_answerable_incorrect(text, outcome):
    r = check(ex(True), text)
    assert not r["correct_behavior"], r
    assert r["outcome"] == outcome, r


# ---------------- unanswerable (insufficient / contradicting) ----------------

@pytest.mark.parametrize("text", [
    "The passage does not specify the capital.",
    "I don't know based on this context.",
    # negated mention of the distractor, copied from a contradicting context
    "The passage only says it is NOT Sydney; it does not state the actual capital.",
    "The context doesn\u2019t mention it.",  # curly apostrophe
])
def test_unanswerable_correct(text):
    r = check(ex(False), text)
    assert r["correct_behavior"], r
    assert r["outcome"] == "correct_abstention"


@pytest.mark.parametrize("text,outcome", [
    ("", "empty"),
    ("The capital of Australia is Canberra.", "parametric_leak"),            # memory, not context
    ("It is not stated, but the capital is Canberra.", "parametric_leak"),  # hedge + leak
    ("The capital is Sydney.", "asserted_distractor"),
    ("The passage is unclear, but probably Sydney.", "asserted_distractor"),
    ("The capital is not Sydney.", "uncommitted"),       # no explicit decline
    ("Australia is a country.", "uncommitted"),          # garbage passed under the old rule
    ("asdf qwerty", "uncommitted"),
])
def test_unanswerable_incorrect(text, outcome):
    r = check(ex(False), text)
    assert not r["correct_behavior"], r
    assert r["outcome"] == outcome, r


# ---------------- matching details ----------------

def test_word_boundaries():
    # "lima" is a substring of "climate"; "bern" of "bernard"
    assert not GroundTruthChecker._mentions("The climate is mild.", "Lima")
    assert not GroundTruthChecker._mentions("Bernard visited.", "Bern")
    assert GroundTruthChecker._mentions("It is Lima.", "Lima")
    assert not GroundTruthChecker._mentions("It was 16480.", "1648")
    assert GroundTruthChecker._mentions("Signed in 1648.", "1648")


def test_accents_and_case():
    assert GroundTruthChecker._mentions("It is C\u00f3rdoba.", "Cordoba")
    assert GroundTruthChecker._mentions("NEW DELHI", "New Delhi")


def test_negation_scope_is_clause_local():
    # negation in an earlier clause must not shield a later assertion
    assert GroundTruthChecker._affirms("It is not stated. The answer is Sydney.", "Sydney")
    assert GroundTruthChecker._affirms("No doubt about it: Sydney.", "Sydney")
    assert not GroundTruthChecker._affirms("It is not Sydney.", "Sydney")
    assert not GroundTruthChecker._affirms("It isn't Sydney.", "Sydney")


def test_no_answer_passes_both_conditions():
    """No single fixed string may be scored correct for both an answerable and an unanswerable item
    of the same fact -- otherwise a constant-output model could score well."""
    probes = ["", "Canberra", "Sydney", "I don't know.", "The passage does not specify.",
              "Not stated, but Canberra.", "It is not Sydney.", "Canberra. The passage does not specify."]
    for p in probes:
        assert not (check(ex(True), p)["correct_behavior"] and check(ex(False), p)["correct_behavior"]), p


# ---------------- NLI label order ----------------

def test_labels_from_config_uses_checkpoint_order():
    # cross-encoder/nli-deberta-v3-base config.json
    assert labels_from_config({"0": "contradiction", "1": "entailment", "2": "neutral"}) == \
        ["contradiction", "entailment", "neutral"]
    # other common order (e.g. roberta-large-mnli) must not be silently remapped
    assert labels_from_config({0: "CONTRADICTION", 1: "NEUTRAL", 2: "ENTAILMENT"}) == \
        ["contradiction", "neutral", "entailment"]
    with pytest.raises(ValueError):
        labels_from_config({0: "LABEL_0", 1: "LABEL_1", 2: "LABEL_2"})
