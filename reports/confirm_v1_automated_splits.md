# Report: confirm_v1

Frozen winner: `L23_a8_k64` (selected on judge only)

| split | metric | effect | 95% CI (fact-clustered) | p (Holm) | rank vs random_direction | vs random_columns | vs random_layers | vs fully_random |
|---|---|---|---|---|---|---|---|---|
| test | judge | -0.0172 | [-0.0642, +0.0294] | 1.000 | p=0.806 | p=0.806 | p=0.968 | p=0.968 |
| test | correctness | +0.0449 | [-0.0064, +0.0962] | 0.669 | p=0.097 | p=0.097 | p=0.032 | p=0.032 |
| holdout | judge | -0.0145 | [-0.0844, +0.0538] | 1.000 | p=0.742 | p=0.871 | p=0.903 | p=0.968 |
| holdout | correctness | -0.0128 | [-0.0577, +0.0321] | 1.000 | p=0.871 | p=0.935 | p=0.935 | p=0.968 |