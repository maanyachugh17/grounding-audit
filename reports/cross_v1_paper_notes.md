# Cross-checkpoint replication

[Preregistration](https://github.com/maanyachugh17/grounding-audit/blob/4c68ffc431b9316d87a434bb92f427a89239fd0d/cross_v1_prereg.md)

On Qwen3.5-0.8B in nonthinking mode, only one of two preregistered criteria passed. The edit increased EOS probability after identical correct rejection prefixes from 39.05% to 40.90% (+1.86 percentage points, 95% CI +0.93 to +2.80). Transferring baseline stop decisions to edited decoding improved accuracy by 3.47 points (95% CI +1.85 to +5.09, paired sign-flip p = 0.00008). The joint replication failed.

| Correct out of 144 | Baseline | Edit | Rescue |
|---|---:|---:|---:|
| Supporting |144|144|144|
| Insufficient |109|91|105|
| Contradicting |44|39|40|

The edit reduced accuracy by 5.32 points (95% CI −8.33 to −2.55). Rescue reversed 14 of 31 regressions and corrected one additional answer, with no losses relative to the edit. This closed 15 of 23 net lost answers. Rescue remained 1.85 points below baseline (95% CI −4.17 to +0.46). Equivalence was not tested.

Mean generated lengths were 41.84, 51.71 and 45.54 tokens respectively. Rescue forced 112 stops and 3 continuations. Secondary EOS changes were −8.81 points for uncertainty and −4.11 for support. Greedy stopping on the fixed uncertainty prefixes remained zero in both arms. These probes cannot establish which free-generation steps caused the gains.

The original Qwen2.5-0.5B-Instruct rescue gains were entirely on contradicting prompts. The shift toward insufficient evidence here is descriptive. The same 144 facts were reused, with the direction refit on separate diagnostics and fixed edit settings. The original length-matched control does not establish superiority over generic shortening on this checkpoint.

Two AI-assisted blinded reviews agreed on 801/832 unique answers. Before locking, the human adjudicator accepted revised AI recommendations changing 29 of 31 initially positive disagreement calls to negative (28 book-source assumptions and one Casablanca item). This was assisted adjudication, not independent human validation. The lock and receipt hashes matched the seal. Recomputing all three accuracy contrasts and three EOS contrasts by fact reproduced the 10,000-bootstrap intervals and 50,000 sign-flip tests.
