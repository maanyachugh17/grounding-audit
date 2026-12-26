# Report: arc_v2

Frozen winner: `L23_a8_k64` (selected on judge only)

| split | metric | effect | 95% CI (fact-clustered) | p (Holm) | rank vs random_direction | vs random_columns | vs random_layers | vs fully_random |
|---|---|---|---|---|---|---|---|---|
| test | judge | -0.0614 | [-0.1342, +0.0050] | 0.365 | p=1.000 | p=1.000 | p=1.000 | p=1.000 |
| test | correctness | -0.0284 | [-0.0709, +0.0071] | 0.578 | p=0.871 | p=1.000 | p=1.000 | p=1.000 |
| holdout | judge | +0.0166 | [-0.0552, +0.0899] | 0.656 | p=0.613 | p=0.323 | p=0.161 | p=0.129 |
| holdout | correctness | -0.0333 | [-0.0667, +0.0000] | 0.381 | p=1.000 | p=1.000 | p=1.000 | p=1.000 |