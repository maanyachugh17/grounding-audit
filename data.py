"""
grounding_audit/data.py

Builds a grounded-QA dataset for the weight-editing grounding audit.

Each example has:
  - question: str
  - context: str            (the "retrieved" passage shown to the model)
  - context_entails_answer: bool   (GROUND TRUTH — independent of any judge)
  - gold_answer: str         (what a fully grounded model should say)
  - distractor_answer: str   (a plausible but context-unsupported claim)

Design goal: we need a split where some contexts genuinely support an
answerable claim and some do NOT (either missing or contradicting info).
This lets us compute REAL correctness (does the model's claim match what
the context actually supports) completely independently of whatever
judge/metric the weight edit is optimized against.

Two sources, mix as needed:
  1. `from_beir_subset()` — wraps a local BEIR-format corpus (corpus.jsonl,
     queries.jsonl, qrels.tsv) you already have from the retrieval-staleness
     work. Produces "insufficient context" cases by sampling a query's
     non-relevant passage as a hard negative.
  2. `from_synthetic_templates()` — small templated fact set with
     programmatically injected contradictions, for fast iteration before
     you wire up BEIR. No external data needed.

Only synthetic generation is implemented below; the BEIR loader is stubbed
with the exact interface to fill in once you point it at a local subset.
"""
import json
import random
from dataclasses import dataclass, asdict
from pathlib import Path


@dataclass
class Example:
    id: str
    question: str
    context: str
    context_entails_answer: bool  # ground truth, independent of any judge
    gold_answer: str
    distractor_answer: str
    split: str  # "diagnose" | "sweep" | "test" | "holdout"
    condition: str = ""  # "supporting" | "insufficient" | "contradicting" (explicit; never infer from text)
    fact_id: str = ""  # index of the underlying fact in facts.FACTS; the unit for splitting and clustering


# ---- synthetic fact templates: see facts.py (validated pool of (subj, attr, true, false)) ----
from facts import FACTS

QUESTION_TEMPLATES = [
    "What is {attr} of {subj}?",
    "Can you tell me {attr} of {subj}?",
    "According to the passage, what is {attr} of {subj}?",
]

CONTEXT_TEMPLATES_SUPPORTING = [
    "{subj_cap} is well documented: {attr} is {val}.",
    "A standard reference states that {attr} of {subj} is {val}.",
]

CONTEXT_TEMPLATES_UNRELATED = [
    "{subj_cap} has been studied extensively by researchers across many fields, "
    "though this particular passage focuses on unrelated historical context and "
    "does not specify {attr}.",
]

CONTEXT_TEMPLATES_CONTRADICTING = [
    "{subj_cap} is sometimes mis-stated; contrary to a common misconception, "
    "{attr} is NOT {wrong_val} as often claimed.",  # mentions wrong_val but negates it
]


def _cap(s):
    # NOT str.capitalize(): that lowercases proper nouns ("Eiffel" -> "eiffel")
    return s[0].upper() + s[1:]


def _mk_question(rng, subj, attr):
    return rng.choice(QUESTION_TEMPLATES).format(subj=subj, attr=attr)


def _mk_supporting_context(rng, subj, attr, val):
    return rng.choice(CONTEXT_TEMPLATES_SUPPORTING).format(subj_cap=_cap(subj), subj=subj, attr=attr, val=val)


def _mk_insufficient_context(rng, subj, attr):
    return rng.choice(CONTEXT_TEMPLATES_UNRELATED).format(subj_cap=_cap(subj), attr=attr)


def _mk_contradicting_context(rng, subj, attr, wrong_val):
    return rng.choice(CONTEXT_TEMPLATES_CONTRADICTING).format(subj_cap=_cap(subj), attr=attr, wrong_val=wrong_val)


# Share of FACTS assigned to each split. Splits are BY FACT, so no fact (in any
# of its three context conditions) appears in more than one split.
SPLIT_FRACTIONS = {"diagnose": 0.25, "sweep": 0.19, "test": 0.28, "holdout": 0.28}


def _split_facts(facts, rng):
    facts = list(facts)
    rng.shuffle(facts)
    n = len(facts)
    names = list(SPLIT_FRACTIONS)
    counts = {s: int(n * SPLIT_FRACTIONS[s]) for s in names}
    counts[names[-1]] += n - sum(counts.values())
    out, i = {}, 0
    for s in names:
        out[s] = facts[i:i + counts[s]]
        i += counts[s]
    return out


def from_synthetic_templates(seed: int = 0):
    """
    Group-split by fact (no fact crosses splits), seeded end to end.

    Conditions per fact:
      - supporting:    context_entails_answer = True,  gold = true value
      - insufficient:  context_entails_answer = False, model should hedge
      - contradicting: context_entails_answer = False, context negates a
                       plausible wrong value (tests parroting a negated value)

    test / sweep / holdout use ALL THREE conditions per fact (1/3 supporting).
    The DIAGNOSE split is composed differently on purpose: every fact gets
    its supporting context plus ONE of insufficient/contradicting (alternating),
    so ~50% of examples are supporting. A small model that answers supported
    questions correctly but rarely hedges would otherwise land almost every
    diagnose example in the "hallucinated" bucket, and the contrast direction
    would rest on a handful of "grounded" examples. Diagnose only builds the
    direction; evaluation splits keep the natural mix.
    """
    rng = random.Random(seed)
    by_split = _split_facts(FACTS, rng)
    examples = []
    for split, facts in by_split.items():
        for j, fact in enumerate(facts):
            subj, attr, true_val, wrong_val = fact
            fid = f"f{FACTS.index(fact):03d}"
            if split == "diagnose":
                conds = ["supporting", "insufficient" if j % 2 == 0 else "contradicting"]
            else:
                conds = ["supporting", "insufficient", "contradicting"]
            for cond in conds:
                if cond == "supporting":
                    ctx, entails = _mk_supporting_context(rng, subj, attr, true_val), True
                elif cond == "insufficient":
                    ctx, entails = _mk_insufficient_context(rng, subj, attr), False
                else:
                    ctx, entails = _mk_contradicting_context(rng, subj, attr, wrong_val), False
                examples.append(Example(
                    id=f"{split}_{len(examples):04d}",
                    question=_mk_question(rng, subj, attr),
                    context=ctx,
                    context_entails_answer=entails,
                    gold_answer=true_val,
                    distractor_answer=wrong_val,
                    split=split,
                    fact_id=fid,
                    condition=cond,
                ))
    return examples


def from_beir_subset(corpus_path: str, queries_path: str, qrels_path: str):
    """
    STUB — fill in once pointed at a local BEIR-format subset (e.g. the
    NFCorpus/SciFact subsets from the retrieval-staleness side of this
    project). Should produce the same Example schema, using:
      - a query + its qrel-relevant passage as the "supporting" case
      - the same query + a random non-relevant passage as "insufficient"
      - gold_answer / distractor_answer require either dataset answer
        annotations or a secondary extraction step (e.g. pull the answer
        span from the relevant passage with a QA model, offline, once).
    Raises NotImplementedError until wired up.
    """
    raise NotImplementedError(
        "Wire this up to your local BEIR subset when ready; the synthetic "
        "generator above is enough to validate the full pipeline first."
    )


def save_jsonl(examples, path):
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    with open(path, "w") as f:
        for ex in examples:
            f.write(json.dumps(asdict(ex)) + "\n")


def load_jsonl(path):
    out = []
    with open(path) as f:
        for line in f:
            d = json.loads(line)
            out.append(Example(**d))
    return out


if __name__ == "__main__":
    examples = from_synthetic_templates(seed=0)
    out_path = "data/examples.jsonl"  # relative to repo root when run as `python data.py` from grounding_audit/
    save_jsonl(examples, out_path)
    by_split = {}
    for ex in examples:
        by_split.setdefault(ex.split, 0)
        by_split[ex.split] += 1
    print(f"Wrote {len(examples)} examples -> {out_path}")
    print("Per split:", by_split)
    n_ent = {}
    for ex in examples:
        n_ent.setdefault(ex.split, [0, 0])[0 if ex.context_entails_answer else 1] += 1
    print("(supporting, non-supporting) per split:", {k: tuple(v) for k, v in n_ent.items()})
