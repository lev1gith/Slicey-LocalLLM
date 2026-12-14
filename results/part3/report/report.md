# Evaluation report

95% intervals are bootstrap intervals (2000 resamples of tasks, not attempts). P(Δ≤0) is the share of resamples in which the first group was not better.

## no_skills

| model | passes | rate | 95% CI | median s | timeout rate | solved at timeout | infra |
|---|---|---|---|---|---|---|---|
| Opus 5.5 | 48/48 | 100% | 100%–100% | 7 | 0% | 0 | 0 |
| mistralai/ministral-3-3b | 0/48 | 0% | 0%–0% | 151 | 92% | 0 | 0 |
| nvidia/nemotron-3-nano-4b | 0/48 | 0% | 0%–0% | 151 | 83% | 0 | 0 |
| qwen3-5-4b | 0/48 | 0% | 0%–0% | 151 | 98% | 1 | 0 |
| **total** | 48/192 | 25% | | | | | |

## final_skills

| model | passes | rate | 95% CI | median s | timeout rate | solved at timeout | infra |
|---|---|---|---|---|---|---|---|
| mistralai/ministral-3-3b | 10/48 | 21% | 4%–44% | 151 | 56% | 0 | 0 |
| nvidia/nemotron-3-nano-4b | 11/48 | 23% | 8%–40% | 151 | 73% | 3 | 0 |
| qwen3-5-4b | 22/48 | 46% | 25%–69% | 93 | 46% | 2 | 0 |
| **total** | 43/144 | 30% | | | | | |

## final_skills vs no_skills

Δ = final_skills minus no_skills; negative time and timeout differences mean final_skills was faster.

| model | final_skills | no_skills | Δ passes | Δ 95% CI | P(Δ≤0) | Δ median s | Δ timeout rate | wins (final_skills better) | losses |
|---|---|---|---|---|---|---|---|---|---|
| mistralai/ministral-3-3b | 10 | 0 | +10 | [+2, +21] | 1% | -1 | -35 pp | 07, 21, 41, 42 | – |
| nvidia/nemotron-3-nano-4b | 11 | 0 | +11 | [+4, +19] | 0% | +0 | -10 pp | 07, 09, 21, 37, 41, 45, 47 | – |
| qwen3-5-4b | 22 | 0 | +22 | [+12, +33] | 0% | -58 | -52 pp | 09, 11, 21, 37, 41, 42, 44, 45, 47 | – |
| **total** | 43 | 0 | +43 | [+27, +60] | 0% | | | | |

Only in no_skills, not compared: Opus 5.5

