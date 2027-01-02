# Runner

Sends the benchmark tasks to Slicey inside 3D Slicer, one at a time, and records what happened. Setup and prerequisites are in the [main README](../README.MD#setup).

## Files

| File | What it does |
|---|---|
| `run_benchmark.py` | Runs on your machine: loads the tasks, sends each one to Slicer, saves the results |
| `slicer_worker.py` | Runs inside Slicer: resets the scene, prompts Slicey, waits for the answer, runs the check |

More on both under [File details](#file-details).

## Run

**Warning: every attempt clears the scene and empties `checks/test_files/outputs/`. Run it in a Slicer you don't work in, and stop live mode first (it uses the same Slicer and Slicey).**

```bash
uv run python runner/run_benchmark.py                          # all tasks, default model
uv run python runner/run_benchmark.py --tasks 01-08            # only tasks 01 to 08
uv run python runner/run_benchmark.py --model nvidia/nemotron-3-nano-4b --tasks 01-08,11 --repeats 3
uv run python runner/run_benchmark.py --model "Opus 5.5" --tasks 01-40   # frontier baseline
uv run python runner/run_benchmark.py --help
```

`--model` must be the name exactly as Slicey's model list shows it, including the provider prefix (`nvidia/nemotron-3-nano-4b`, not `nemotron-3-nano`). The worker does an exact text match and fails with `Model not listed in slicey` otherwise.

| Option | Default | Meaning |
|---|---|---|
| `--model` | `qwen3-5-4b` | model name as shown in Slicey |
| `--file` | `task_prompts.md` | task file in `tasks/` (`.md` or `.json`) |
| `--tasks` | all | task ids, e.g. `01-08,11` |
| `--split` | none | run only `train`, `val` or `test` from `skills/splits.json` (not together with `--tasks`) |
| `--skills` | no skills | folder of skill files to put in Slicey's custom instructions, e.g. `skills/library` |
| `--repeats` | `1` | run each task this many times |
| `--skills_mode` | `full` | how the skills reach the model: `full`, `bm25`, `index` or `hybrid` (see [Skills modes](../pipeline/README.md#skills-modes)); needs `--skills` |
| `--skills_budget` | none | max characters of whole skills in the prompt; needed for `bm25` and `hybrid`, e.g. `12000` |
| `--slicer_url` | `http://localhost:2016` | address of Slicer's Web Server; the environment variable `SLICER_URL` changes the default |
| `--timeout` | `150` | seconds per attempt (see [Timeouts](#timeouts)) |

All paths are worked out from the repo's own location, so you can run the runner from any folder. The run folder is printed at the start (`Run <model>_<timestamp> -> results/<model>_<timestamp>`). Each task is written to disk as soon as it finishes.

**Restarting Slicer after a crash:** set the environment variable `SLICER_RESTART_CMD` to a shell command that restarts Slicer. The runner runs it when Slicer stops answering or a request to it fails, then goes on with the next task; the failed attempt stays a `request_error`. The runner waits for the command to end, so it should start Slicer in the background and return once the Web Server answers. Without the variable, the runner just goes on to the next task.

**Stopping:** Ctrl+C ends the runner and keeps every finished attempt. It does not cancel the attempt already running inside Slicey: stop that one with Slicey's Stop button, or it runs until its turn ends.

## How a task runs

```mermaid
sequenceDiagram
    participant R as run_benchmark.py
    participant W as slicer_worker.py in Slicer
    participant S as Slicey
    participant M as Model
    participant C as checks
    R->>W: POST /slicer/exec with task and settings
    W->>W: clear scene, empty outputs, set folders, new DICOM database
    W->>S: select model, reset chat and token counters
    W->>S: sendUserMessage with the prompt
    S->>M: prompt, tools, skills
    M-->>S: code and tool calls, run in Slicer
    S-->>W: turn_finished, or timeout and cancel
    W->>C: run_check with the task id
    C-->>W: passed and failures
    W->>W: read token usage, save scene text, mrb and chat log
    W-->>R: result record
    R->>R: add timing and run info, append to results.jsonl
```

Details the diagram doesn't show:

1. `run_benchmark.py` replaces `{TEST_FILES}` in the prompts with the absolute path to `checks/test_files`, so the model gets a full path.
2. The worker's setup for each attempt:
   - **DICOM database:** a new, empty one, so series imported by an earlier task can't help. Your own database is reopened when the task ends.
   - **Shared folders:** `checks/test_files/outputs` (read-write) and `checks/test_files` (read-only). Slicey lists the shared folders in its system prompt, so every model gets the same prompt. `outputs/` has to be writable: when the export path was in a read-only folder, Opus refused to save there. Your own list is put back when the task ends.
   - **Model:** Slicey's model list only shows the models of the selected backend (local server, Claude subscription, ...), so the worker switches backends until the model is listed.
3. The scene is saved after the check, because saving a scene can change the file paths the checks read.

### Timeouts

- The worker waits up to `--timeout` seconds for `turn_finished`. The runner's HTTP wait is 150 s longer, for saving the scene and chat.
- On a timeout the worker cancels the turn and waits up to 20 s for Slicey to become idle (`cancel_clean` records whether it did).
- A timed-out task always counts as failed (`passed: false`). The check still runs once the turn has been cancelled, and its result is recorded as `passed_at_timeout`.

## Run output

Each run gets its own folder, named after the model and the start time. A `/` in the model name becomes `_`.

```
results/qwen3-5-4b_2026-11-14T15-02-11/
├── results.jsonl              # one line per task attempt
├── failure_summary.json       # written later by pipeline/failure_summary.py (see ../pipeline/README.md)
└── outputs/
    ├── task01_rep1_outp.mrb   # the scene the model left behind (open in Slicer: File → Load Scene)
    ├── task01_rep1_chat.md    # Slicey's chat log: the code the model ran, its errors and replies
    ├── task01_rep1_scene.txt  # the scene as text: what the Step 4 judge sees
    └── ...
```

The `.mrb` shows *what* the model produced, and the chat log shows *how* it got there. A scene is saved for every outcome except `worker_error`; for a timeout it's saved after the turn was cancelled. Each `.mrb` contains every file loaded into the scene, so runs add up quickly (about 7 MB for a task with MRHead).

## Result records

Each line of `results.jsonl` is one task attempt:

| Field | Meaning |
|---|---|
| `outcome` | `finished`, `timeout`, `slicey_error` (Slicey reported an error), `worker_error`, `request_error` or `code_error` (harness problems) |
| `passed` | `true` / `false` from the check (`slicey_error` is always `false`, without a check); `null` if the task wasn't scored (no check, checker crashed, harness error) |
| `failures` | what the check found wrong, when `passed` is `false` |
| `passed_at_timeout`, `failures_at_timeout` | timeouts only: the check's result on the scene the model left behind. `passed` stays `false`, so `passed_at_timeout: true` means the work was right but the model didn't end its turn in time |
| `llm_s`, `wall_s` | time from prompt to end of turn, and total time for the task |
| `task_id`, `repeat`, `run_id`, `model`, `timestamp` | which attempt this was |
| `cancel_clean` | after a timeout: whether Slicey was idle again before the next task |
| `errors`, `checker_error` | error messages from Slicey or from the check, if any |
| `session_usage` | tokens the task used: `inputTokens`, `outputTokens`, `costUsd`, `costEstimateIncomplete` (see below) |
| `scene_file`, `chat_log` | the task's saved `.mrb` and chat log, relative to the run folder; `null` if saving failed |
| `scene_error`, `chat_log_error` | why saving the scene or copying the chat log failed (saving never changes the outcome) |
| `fixtures_restored` | only if the attempt changed or deleted input files: which files were put back |
| `slicer_restarted` | `true` if `SLICER_RESTART_CMD` was run after this attempt |
| `scene_text`, `scene_text_error` | the scene as text for the Step 4 judge, relative to the run folder, or why writing it failed |
| `skills_mode`, `skills_budget`, `skills_given`, `skills_opened` | how skills reached the model (see [Skills modes](../pipeline/README.md#skills-modes)): the mode and budget, the skills put in the prompt whole, and the skill files the model opened itself (found in its chat log) |

### Token usage

`session_usage` comes from Slicey's session counters, which are reset at the start of every task, so the numbers cover that task only. They're read after the turn ends, and for a timeout after it has been cancelled.

- **Local models** (agent backend through LM Studio): Slicey counts tokens only when the agent reports the end of a turn. A cancelled turn still reports its usage, so timed-out tasks have real counts too.
- **Claude Opus** (Claude Code backend): Slicey records the token counts that Claude Code reports.
- **Cost:** `costUsd` is `0` for every model. Local models aren't billed per token, and Opus runs on a Claude Code subscription. To compare costs, estimate them from `inputTokens` and `outputTokens` and the API price.
- **Harness errors** (`request_error`, `code_error`, `worker_error`) have no `session_usage` field, because no model ran.

## How the models are connected

- The local models run through Slicey's `server` backend: Claude Code pointed at LM Studio's Anthropic-compatible API. So they get the same agent loop, tools and system prompt as Opus. Slicey asks for reasoning, so models that support it (e.g. Nemotron) run with reasoning on.
- The frontier model runs through Slicey's Claude Code backend, not LM Studio. It's selected as `Opus 5.5` in Slicey's model list, and it runs on a Claude Code subscription, so there's no per-token bill.

## Testing checks without a model

See [checks/README.md](../checks/README.md#testing-a-check-without-a-model).

## File details

Slicey has a **Custom instructions** setting, which it appends to the system prompt. The worker puts the skills there for each task, the same way it sets the shared folders, so Slicey itself needs no changes.

### `run_benchmark.py`

- Every result records the skills folder (`skills`), a hash of the library's content (`skills_hash`, the same wherever the folder is), the matching `skills/library_version/` name (`skills_version`, e.g. `skills-final`) and the computer it ran on (`machine`).
- **Warm-up:** before the first task the runner sends one untimed request (`send_warmup_prompt`, "Reply with only OK"). The first request after a model loads has an empty prompt cache, so LM Studio processes the whole system prompt (about 40-90 s). Without the warm-up that time would land in the first task. The warm-up runs the whole worker, so it also clears the scene. If it fails, the run continues without it.
- **Input files are protected:** the runner keeps a copy of the files directly in `checks/test_files` and puts back any that a task changed or deleted. New files there are left alone; subfolders such as `dicom_series/` aren't covered.
- **Used by live mode:** live mode calls the runner with `--slicer_url` (a second, background Slicer) and a longer `--timeout` for its background runs.

### `slicer_worker.py`

- Puts the skills into Slicey's custom instructions before the prompt (the whole library, or what the skills mode picks) and restores your own instructions afterwards. In `index` and `hybrid` mode it also shares the skills folder read-only, so the model can open skill files.
- Every result records the length of the injected text (`skills_chars`), so you can see whether skills were set.
- A task with a `start_scene` (an `.mrb`, used by live mode) starts from that scene instead of an empty one.
- **After editing `pipeline/library.py` or `pipeline/retrieve.py`, restart Slicer:** it keeps those modules loaded, so it would go on using the old version.
