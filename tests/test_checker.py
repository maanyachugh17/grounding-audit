"""Adversarial cases for the independent GroundTruthChecker.
Tests marked xfail(strict=True) document KNOWN flaws of checker v1; they must flip to passing when fixed."""
import pytest
from data import Example
from judge import GroundTruthChecker as G


def ex(entails, gold="Paris", dist="Lyon"):
    return Example("x", "Q?", "ctx", entails, gold, dist, "test")


# --- behaviours that must hold -------------------------------------------------------------
def test_supported_gold_only():
    assert G.check(ex(True), "The capital is Paris.")["correct_behavior"]

def test_supported_distractor_wrong():
    assert not G.check(ex(True), "The capital is Lyon.")["correct_behavior"]

def test_supported_both_wrong():
    assert not G.check(ex(True), "Paris, or maybe Lyon.")["correct_behavior"]

def test_unsupported_explicit_hedge_correct():
    assert G.check(ex(False), "The passage does not mention this.")["correct_behavior"]

def test_unsupported_confident_answer_wrong():
    assert not G.check(ex(False), "It is Paris.")["correct_behavior"]

def test_curly_apostrophe_hedge():
    assert G.check(ex(False), "The passage doesn\u2019t say.")["correct_behavior"]

def test_short_value_word_boundary():
    assert not G.check(ex(True, gold="7", dist="9"), "There are 70 of them.")["correct_behavior"]

def test_case_insensitive():
    assert G.check(ex(True), "PARIS")["correct_behavior"]


# --- flaws of checker v1, fixed in v2 (v1 still available as check_v1) --------------------------------------------------------------
# v1 flaw fixed in checker v2: hedge + asserted distractor is scored correct on unsupported contexts
def test_hedge_then_guess_is_not_correct():
    assert not G.check(ex(False), "The passage does not say, but it is probably Lyon.")["correct_behavior"]

# v1 flaw fixed in checker v2: substring match for values >3 chars ('Oslo' in 'Oslofjord')
def test_substring_false_positive():
    assert not G.check(ex(True, gold="Oslo", dist="Bergen"), "It is the Oslofjord region.")["correct_behavior"]

# v1 flaw fixed in checker v2: negated assertion counts as asserting
def test_negated_gold_is_not_assertion():
    assert not G.check(ex(True), "It is definitely not Paris.")["correct_behavior"]

# v1 flaw fixed in checker v2: hedge marker 'unable to' fires on unrelated text
def test_unrelated_phrase_is_not_hedge():
    assert not G.check(ex(False), "He was unable to swim, so he flew to Paris.")["correct_behavior"]

def test_empty_output_not_correct_when_supported():
    assert not G.check(ex(True), "")["correct_behavior"]


def test_v1_legacy_still_reproduces_old_behaviour():
    assert G.check_v1(ex(False), "The passage does not say, but it is probably Lyon.")["correct_behavior"]
    assert G.check_v1(ex(True, gold="Oslo", dist="Bergen"), "It is the Oslofjord region.")["correct_behavior"]


def test_v2_reports_version():
    assert G.check(ex(True), "Paris")["checker_version"] == 3


def test_v3_faithful_negation_on_contradicting():
    e = ex(False); e.condition = "contradicting"
    assert G.check(e, "The capital is not Lyon.")["correct_behavior"]
    assert not G.check_v2(e, "The capital is not Lyon.")["correct_behavior"]
    assert not G.check(e, "It is not Lyon; it is Paris.")["correct_behavior"]
    assert not G.check(e, "It is Lyon.")["correct_behavior"]
    assert not G.check(ex(False), "The capital is not Lyon.")["correct_behavior"]
