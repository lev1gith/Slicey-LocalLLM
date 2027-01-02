# Slicey-LocalLLM

A benchmark for how well local language models can drive [3D Slicer](https://www.slicer.org/) through the Slicey assistant. Each task is a natural-language prompt (e.g. "load this NRRD file"). The runner sends it to Slicey, waits for the model to finish, then checks the resulting Slicer scene automatically and records pass/fail.

The goal is to compare small local models with a frontier model on the same tasks, and to measure how much written guidance improves the local ones. The original plan is in [`docs/workplan.md`](docs/workplan.md).

## Overview

Local models on their own fail almost every task, often because they make up Slicer functions that don't exist. The project tries to fix that with a **skills library**: short, reusable instructions written by the frontier model (Claude Opus 5.5) and given to the local models.

![Skills library pipeline](docs/images/skills_library.png)

1. **[Build](pipeline/README.md#step-1-initial-library-build):** the frontier model reads the local models' failed training chats and writes the first skills.
2. **[Refine](pipeline/README.md#step-2-refinement):** it edits the skills in rounds. A round is kept only if the validation score goes up and no task gets clearly worse.
3. **[Evaluate](pipeline/step3-eval/README.md):** the library is frozen and measured on test tasks it has never seen.
4. **[Unknown tasks](pipeline/step4-autoskill/README.md):** the library keeps growing in use. When a local model fails at something new, the frontier model solves it once and writes a skill. This works for new benchmark tasks and live, while you work in Slicey.

### Results so far

Passed attempts on the test tasks (16 tasks, 3 attempts each), from Step 3's [report](results/part3/report/report.md):

| Model | Without skills | With skills (`skills-final`) |
|---|---|---|
| `qwen3-5-4b` | 0/48 | 22/48 |
| `nvidia/nemotron-3-nano-4b` | 0/48 | 11/48 |
| `mistralai/ministral-3-3b` | 0/48 | 10/48 |
| Opus 5.5 | 48/48 | not run |

With a larger, hand-restructured library (`skills-adv`) and 378 tasks (01–48 and 67–396, one attempt each), local models that fit in 16 GB pass most tasks: Gemma 4 12B 372, Ministral 3 8B 356. These tasks were used to develop the library, so this is not a held-out result. Details: [`results/local_models_summary.md`](results/local_models_summary.md).

## Repository structure

| Folder | Contents |
|---|---|
| [`runner/`](runner/README.md) | Runs the benchmark: options, how a task runs, the result files |
| [`pipeline/`](pipeline/README.md) | Builds and refines the skills (Steps 1 and 2), skills modes |
| [`pipeline/step3-eval/`](pipeline/step3-eval/README.md) | Compares runs with and without skills |
| [`pipeline/step4-autoskill/`](pipeline/step4-autoskill/README.md) | New skills for unknown tasks: benchmark mode and live mode |
| [`skills/`](skills/README.md) | The skills library, its versions, the task split and the prompts |
| [`checks/`](checks/README.md) | The automatic checks that decide whether a task passed |
| [`checks/test_files/`](checks/test_files/README.md) | The data the tasks use. `outputs/` is where tasks write files; **it's emptied before every task** |
| `tasks/` | The task prompts: `task_prompts.md` (one `### <id> — <title>` section each) and a JSON version |
| `tools/` | `json_converter.py` converts `task_prompts.md` to JSON |
| `results/` | One folder per run, and the results of each step |
| `docs/` | [Workplan](docs/workplan.md), [candidate tasks](docs/tasks.md), [project history](docs/history.md) |

## Setup

### What you need

- **3D Slicer 5.13** with the **Slicey** extension (Sandbox)
- **[LM Studio](https://lmstudio.ai/)** and a model that supports tool use. Most testing was done with [Qwen3.5 4B](https://huggingface.co/gguf/Qwen3.5-4B-GGUF) (Q4_K_M, 2.8 GB)
- **[uv](https://docs.astral.sh/uv/getting-started/installation/)**, which installs Python and the packages by itself
- **Claude Code, logged in with a Claude subscription:** only for live mode, Step 4 and the Opus baseline

### Steps

1. Clone the repo and go into its folder. Run all commands from there.
2. In LM Studio, set these in the model's **default** settings, because Slicey's first request loads the model with them:
   - Context Length: `32768`
   - Max Concurrent Predictions: `1` ([why](docs/history.md#setup-choices))
3. In Slicer, start the **Web Server** module on port `2016`, with "Slicer API" and "Slicer API exec" turned on (under Advanced).
4. Connect Slicey to LM Studio's server (default `http://localhost:1234`).
5. **For Opus and live mode:** in Slicey, choose the Claude subscription and check the Claude Code login once, then switch back to the local model.

Check that Slicer can be reached:

```bash
curl -X POST http://localhost:2016/slicer/exec --data '__execResult = {"hello": 1}'
```

It should answer `{"hello": 1}`.

### Python environment

Put `uv run` in front of every command. The first one creates `.venv/` and installs the packages from `uv.lock`; you don't have to activate anything. To type plain `python …` instead, activate the environment in each new terminal:

- **macOS, Linux:** `source .venv/bin/activate`
- **Windows:** `.venv\Scripts\activate`

Without uv, any Python 3.9 or newer with `requests` works too. Code that runs inside Slicer uses Slicer's own Python.

### Models tested

| Model | Role | Parameters | Size | Quantization | Max context |
|---|---|---:|---:|---|---:|
| `mistralai/Ministral-3` | local | 3B | 3.0 GB | Q4_K_M | 262,144 |
| `nvidia/nemotron-3-nano` | local | 4B | 2.8 GB | Q4_K_M | 1,048,576 |
| `qwen3-5-4b` | local | 4.3B | 2.8 GB | Q4 | 262,144 |
| `Llama-3.2-3B-Instruct` | local | 3.2B | ~2.0 GB | Q4_K_M | 131,072 |
| `granite-4.0-micro` | local | 3B | 2.1 GB | Q4_K_M | 131,072 |
| Claude Opus 5.5 (`claude-opus-5-5`) | frontier baseline | — | hosted | — | — |

- All local models ran with the two LM Studio settings above and otherwise its defaults.
- The test computer is a 2025 MacBook Air (M4) with 16 GB of memory, shared by Slicer, LM Studio and the model. That's why the models are this small; [more on the choice](docs/history.md#which-models).
- All data is public sample data or small synthetic files.

## Running the benchmark

**Before you start:** a run clears the open scene and empties `checks/test_files/outputs`, so save your work first. Stop live mode, and set Slicey's approval to "Accept all actions" for the run.

```bash
uv run python runner/run_benchmark.py --model qwen3-5-4b --tasks 02
uv run python runner/run_benchmark.py --model qwen3-5-4b --split val --repeats 3 --skills skills/library_version/skills-s4-01
```

The first command is a quick test with one task. The second runs all validation tasks three times with the skills library. Results go to `results/<model>_<time>/`. All options and result fields: [`runner/README.md`](runner/README.md).

## Live mode

Live mode watches your own requests in Slicey. When one fails, Opus can redo it, and the project tries to write a skill from that in the background.

```bash
uv run python pipeline/step4-autoskill/live.py start
uv run python pipeline/step4-autoskill/live.py stop
```

Start a new chat after `start`. **Don't keep your own files in `checks/test_files/outputs`:** the background tests empty it. How to use it: [Step 4](pipeline/step4-autoskill/README.md#running-it).

## Adding your own tasks

Add the task to the end of `tasks/task_prompts.md` with the next free number, then run it with `--tasks <number>`:

```markdown
### 397 — Short title
Load `{TEST_FILES}/MRHead.nrrd` as `MRHead` and ...
```

`{TEST_FILES}` stands for the full path of `checks/test_files`. A new task has no check, so its `passed` is `null` until you [add one](checks/README.md).
