# Panel of three: choice of engineer and temperature (validation split only)

The plan: start with Qwen2.5-1.5B engineers at temperature 0.7; if one engineer's SQL is right on under half of
the full items, use Phi-4-mini. Temperature chosen by the better rule's validation macro-F1; three engineers kept
(the team's design). Written before the panel was run on test.

| Engineers | Temperature | One engineer right on full items | macro-F1 (3), rule A | macro-F1 (3), rule B |
|---|---|---|---|---|
| Qwen2.5-1.5B | 0.7 | 34.2 | 31.7 | 33.7 |
| Phi-4-mini | 0.3 | 26.5 | 39.1 | 35.7 |
| Phi-4-mini | 0.7 | 28.2 | 34.7 | 31.1 |
| Phi-4-mini | 1.0 | 29.1 | 35.8 | 34.7 |

All numbers are percentages. Chosen: Phi-4-mini at 0.3 (highest rule: 39.1 under rule A).
