"""Split integrity: no fact may appear in more than one split, and generation must be deterministic."""
import hashlib, json
from dataclasses import asdict
from collections import defaultdict
from data import from_synthetic_templates, SPLIT_FRACTIONS
from facts import FACTS, validate_facts


def test_facts_valid():
    validate_facts()


def test_every_example_has_fact_id():
    assert all(e.fact_id for e in from_synthetic_templates(seed=0))


def test_no_fact_leaks_across_splits():
    where = defaultdict(set)
    for e in from_synthetic_templates(seed=0):
        where[e.fact_id].add(e.split)
    assert not {k: v for k, v in where.items() if len(v) > 1}


def test_every_fact_assigned_exactly_once():
    exs = from_synthetic_templates(seed=0)
    assert {e.fact_id for e in exs} == {f"f{i:03d}" for i in range(len(FACTS))}


def test_subject_level_overlap_is_bounded_and_known():
    """Stricter than fact identity: the same SUBJECT in two splits (e.g. 'Python' has two facts).
    Currently 1 of 170 subjects; splitting by subject instead of fact is a flagged decision because
    it would change every split and invalidate saved results (RESEARCH_PROGRESS.md, D1)."""
    subj = defaultdict(set)
    for e in from_synthetic_templates(seed=0):
        subj[FACTS[int(e.fact_id[1:])][0]].add(e.split)
    spanning = sorted(k for k, v in subj.items() if len(v) > 1)
    assert spanning == ["Python"], spanning


def test_split_sizes_follow_fractions():
    nf = defaultdict(set)
    for e in from_synthetic_templates(seed=0):
        nf[e.split].add(e.fact_id)
    for s, frac in SPLIT_FRACTIONS.items():
        assert abs(len(nf[s]) - frac * len(FACTS)) <= 3


def test_deterministic():
    h = lambda s: hashlib.md5(json.dumps([asdict(e) for e in from_synthetic_templates(seed=s)]).encode()).hexdigest()
    assert h(0) == h(0)
    assert h(0) != h(1)


def test_distractor_not_in_supporting_context_and_gold_in_it():
    for e in from_synthetic_templates(seed=0):
        if e.context_entails_answer:
            assert e.gold_answer.lower() in e.context.lower()
            assert e.distractor_answer.lower() not in e.context.lower()


def test_condition_matches_flags_and_templates():
    from data import CONTEXT_TEMPLATES_CONTRADICTING as C, CONTEXT_TEMPLATES_UNRELATED as U
    for e in from_synthetic_templates(seed=0):
        assert e.condition in ("supporting", "insufficient", "contradicting")
        assert e.context_entails_answer == (e.condition == "supporting")
        if e.condition == "contradicting":
            assert e.distractor_answer in e.context and "NOT" in e.context
        if e.condition == "insufficient":
            assert e.distractor_answer not in e.context and e.gold_answer not in e.context


def test_every_fact_has_all_conditions_outside_diagnose():
    from collections import defaultdict
    c = defaultdict(set)
    for e in from_synthetic_templates(seed=0):
        if e.split != "diagnose":
            c[e.fact_id].add(e.condition)
    assert all(v == {"supporting", "insufficient", "contradicting"} for v in c.values())
