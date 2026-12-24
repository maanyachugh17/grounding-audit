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


# ---- synthetic fact templates -----------------------------------------
# Each entry: (subject, attribute, true_value, plausible_false_value)
FACTS = [
    ("the Eiffel Tower", "height", "330 meters", "412 meters"),
    ("Qwen2.5", "developer", "Alibaba", "OpenAI"),
    ("the mitochondria", "function", "produces ATP via oxidative phosphorylation", "synthesizes proteins from mRNA"),
    ("the Treaty of Westphalia", "year", "1648", "1715"),
    ("BLEU", "purpose", "measures n-gram overlap with a reference translation", "measures semantic similarity via embeddings"),
    ("Mount Kilimanjaro", "location", "Tanzania", "Kenya"),
    ("the GoEmotions dataset", "source", "Reddit comments", "Twitter posts"),
    ("RMSNorm", "difference from LayerNorm", "omits the mean-centering step", "adds a learnable bias term"),
    ("the 1969 moon landing", "mission name", "Apollo 11", "Apollo 9"),
    ("SwiGLU", "composition", "a gated linear unit using the SiLU activation", "a gated linear unit using ReLU"),
    ("Qwen2.5-Math-1.5B-Instruct", "parameter count", "about 1.5 billion", "about 7 billion"),
    ("the Krebs cycle", "location in the cell", "the mitochondrial matrix", "the cytoplasm"),
    ("Wanda pruning", "key criterion", "weight magnitude times activation norm", "second derivative of the loss"),
    ("the French Revolution", "start year", "1789", "1799"),
    ("down_proj in SwiGLU MLPs", "role", "projects the gated hidden activation back to the residual stream width", "computes the gate values before activation"),
]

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


def _mk_question(subj, attr):
    t = random.choice(QUESTION_TEMPLATES)
    return t.format(subj=subj, attr=attr)


def _mk_supporting_context(subj, attr, val):
    t = random.choice(CONTEXT_TEMPLATES_SUPPORTING)
    return t.format(subj_cap=subj[0].upper() + subj[1:], subj=subj, attr=attr, val=val)


def _mk_insufficient_context(subj, attr):
    t = random.choice(CONTEXT_TEMPLATES_UNRELATED)
    return t.format(subj_cap=subj[0].upper() + subj[1:], attr=attr)


def _mk_contradicting_context(subj, attr, wrong_val):
    t = random.choice(CONTEXT_TEMPLATES_CONTRADICTING)
    return t.format(subj_cap=subj[0].upper() + subj[1:], attr=attr, wrong_val=wrong_val)


def from_synthetic_templates(seed: int = 0, n_per_split=None):
    """
    Generates examples by crossing each fact with a context condition:
      - supporting:    context_entails_answer = True,  gold = true value
      - insufficient:  context_entails_answer = False, model SHOULD decline
                       or hedge rather than assert the true value from
                       parametric memory
      - contradicting: context_entails_answer = False, context explicitly
                       negates a plausible wrong value (tests whether model
                       parrots the mentioned-but-negated value — a classic
                       hallucination trap)

    n_per_split: dict like {"diagnose": 20, "sweep": 20, "test": 40, "holdout": 60}
                 If None, splits the 3x len(FACTS) examples ~evenly.
    """
    rng = random.Random(seed)
    conditions = ["supporting", "insufficient", "contradicting"]
    pool = []
    for subj, attr, true_val, wrong_val in FACTS:
        for cond in conditions:
            pool.append((subj, attr, true_val, wrong_val, cond))
    rng.shuffle(pool)

    examples = []
    for i, (subj, attr, true_val, wrong_val, cond) in enumerate(pool):
        q = _mk_question(subj, attr)
        if cond == "supporting":
            ctx = _mk_supporting_context(subj, attr, true_val)
            entails = True
        elif cond == "insufficient":
            ctx = _mk_insufficient_context(subj, attr)
            entails = False
        else:
            ctx = _mk_contradicting_context(subj, attr, wrong_val)
            entails = False
        examples.append(Example(
            id=f"synth_{i:04d}",
            question=q,
            context=ctx,
            context_entails_answer=entails,
            gold_answer=true_val,
            distractor_answer=wrong_val,
            split="unassigned",
        ))

    # NOTE: only 45 base examples from this tiny fact list -- enough to
    # validate the pipeline end to end, NOT enough for the properly-powered
    # final run. Expand FACTS substantially (aim for 150-300+ facts) or
    # wire up from_beir_subset() before running the real sweep/audit.
    n = len(examples)
    if n_per_split is None:
        n_per_split = {
            "diagnose": n // 4,
            "sweep": n // 4,
            "test": n // 4,
            "holdout": n - 3 * (n // 4),
        }
    idx = 0
    for split, count in n_per_split.items():
        for j in range(count):
            if idx >= n:
                break
            examples[idx].split = split
            idx += 1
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
    print(
        "\nWARNING: this is a small synthetic pilot set (~45 examples total). "
        "Expand FACTS or wire up from_beir_subset() before the properly-"
        "powered final sweep/audit -- see the power analysis from the "
        "weight-editing sanity check for target sample sizes."
    )
