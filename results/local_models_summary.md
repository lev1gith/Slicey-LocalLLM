# Local models with the `skills-adv` library (tasks 01-48 and 67-396)

One repeat per task, 150 s per task. Local models ran in LM Studio (4-bit GGUF files, 32,768-token
context) on one RTX 3090; skills were given in `hybrid` mode with a 12,000-character budget. The
library was tuned with qwen3.5-4b only, so the comparison favours that model.

Slicey ran the scripts with stepwise execution and the API pre-check, which are on for local models:
a script that uses a name that does not exist is rejected before it runs, and if a statement fails,
what ran before it is kept and the model sends only the rest.

## All 378 tasks

| Model | File size | Passed | Run |
|---|---|---|---|
| google/gemma-4-12b-qat | 7.15 GB | **372** (98.4%) | `google_gemma-4-12b-qat_2027-01-01T13-36-21` |
| mistralai/ministral-3-8b | 6.06 GB | 356 (94.2%) | `mistralai_ministral-3-8b_2027-01-01T16-37-54` |
| qwen/qwen3.5-9b | 6.55 GB | | |
| qwen3.5-4b | 3.46 GB | | |

## qwen3.5-4b on tasks where its scripts fail

55 tasks in which qwen3.5-4b had a failed script in an earlier run: 42 passed
(`qwen3.5-4b_2026-12-31T13-19-09` up to task 239, `qwen3.5-4b_2026-12-31T13-36-20` for the rest).
Nine tasks are in both runs and three of them changed between pass and fail, so differences of a
few tasks are noise.

qwen3.5-4b follows "send only the rest" only in part: it leaves out the loading line but creates
other nodes again, so its failures here are mostly duplicated nodes. The API pre-check stopped 39
of its scripts before they ran.

## Claude through the Claude subscription backend, no skills, 20 tasks

| Run | Mode | Passed | Scripts | Failed scripts |
|---|---|---|---|---|
| `Sonnet 5.5_2026-12-31T11-11-42` | variables kept between scripts | 19 / 20 | 43 | 9 |
| `Sonnet 5.5_2026-12-31T11-17-08` | a new namespace for every script | 16 / 20 | 52 | 18 |
| `Sonnet 5.5_2026-12-31T15-00-28` | variables kept, stepwise execution and API pre-check | 18 / 20 | 46 | 11 |

In the stepwise run a script failed part-way in 8 tasks; each time only the rest was sent and the
task passed. (In Slicey, stepwise execution is off for Claude by default.)

The run folders named above are not in the repository. They are in one zip file, with `results.jsonl` and the chat
logs of each run (no scene files; user and computer names in paths are replaced):
[local-model-results.zip](https://github.com/lassoan/Slicey-LocalLLM/releases/download/results/local-model-results.zip).
