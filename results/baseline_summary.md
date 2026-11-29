# Baseline results (no skills)

Tasks 01–40, one repeat each, 150 s per task. Local models ran in LM Studio with a 32,768-token context.

| Model | Run | Passed | Finished / timeout | Median time per task | Output tokens (all tasks) |
|---|---|---|---|---|---|
| Opus 5.5 | `Opus 5.5_2026-11-29T12-34-07` | **38 / 40** | 39 / 1 | 11 s | 42k |
| qwen3-5-4b | `qwen3-5-4b_2026-11-26T23-28-28` | 1 / 40 | 2 / 38 | 151 s | 104k |
| nvidia/nemotron-3-nano-4b | `nvidia_nemotron-3-nano-4b_2026-11-27T18-37-44` | 0 / 40 | 7 / 33 | 151 s | 57k |
| mistralai/ministral-3-3b | `mistralai_ministral-3-3b_2026-11-28T22-42-46` | 0 / 40 | 8 / 32 | 151 s | 96k |
| llama-3.2-3b-instruct | `llama-3.2-3b-instruct_2026-11-29T11-04-57` | 0 / 40 | 20 / 20 | 128 s | 61k |

Opus by split: train 23 / 24, val 8 / 8, test 7 / 8.

## Opus failures

- **15, smooth a segment** (finished, failed). The original `TumorMask` was changed: 375 voxels instead of 1566 (Dice 0.386). The task asked for the smoothed copy as a separate segment and the original unchanged.
- **21, measure an angle** (timeout). The scene was already correct when time ran out (`passed_at_timeout` true), but the turn never finished. It's a stalled session, not a wrong answer.

## Local models

- The only pass is qwen3-5-4b on task 01, loading a NRRD volume.
- Even the simplest load tasks fail. The usual first failure is that the expected node was never created ("expected 1 … named '…', found 0"):

  | Model | Expected node missing | Extra data nodes | Other |
  |---|---|---|---|
  | qwen3-5-4b | 27 | 3 | 9 (+1 passed) |
  | nemotron-3-nano-4b | 36 | 0 | 4 |
  | ministral-3-3b | 20 | 1 | 19 |
  | llama-3.2-3b-instruct | 36 | 0 | 4 |

- Most tasks run until the 150 s limit. llama finishes half its tasks early, but without doing the work.
