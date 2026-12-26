# Slicey-LocalLLM

A benchmark for how well local language models can drive [3D Slicer](https://www.slicer.org/) through the Slicey assistant. Each task is a natural-language prompt (e.g. "load this NRRD file"). The runner sends it to Slicey, waits for the model to finish, then checks the resulting Slicer scene automatically and records pass/fail.

The goal is to compare small local models against a frontier model on the same tasks, and then measure how much guidance techniques (code examples, recipes, error feedback) improve the local models. See [`docs/workplan.md`](docs/workplan.md) for the full plan.

## Setup

### Hardware

| | |
|---|---|
| Computer | 2025 MacBook Air, Apple M4 |
| Memory | 16 GB unified memory |

Slicer, the model server, macOS and the model all share the same 16 GB. The models were chosen to leave enough room for Slicer while they run. All data used is public sample data or small synthetic fixtures.

### Local model server: LM Studio

[LM Studio](https://lmstudio.ai/) serves the local models. It was chosen because:

- it gave the best performance of the local servers tried on this machine;
- it runs natively on Apple Silicon;
- it provides a local API server that Slicey connects to;
- it makes it easy to load models and see which model is serving requests.

Alternatives considered:

- **Docker Model Runner** uses `llama.cpp` with Metal on Apple Silicon. It's useful for container-based, repeatable setups.
- **vLLM** is the usual choice on Linux with an NVIDIA GPU. Its Apple Silicon support is experimental, so it isn't used here.

### Models

| Model | Role | Parameters | Size | Quantization | Max context |
|---|---|---:|---:|---|---:|
| `mistralai/Ministral-3` | local | 3B | 3.0 GB | Q4_K_M | 262,144 |
| `nvidia/nemotron-3-nano` | local | 4B | 2.8 GB | Q4_K_M | 1,048,576 |
| `qwen3-5-4b` | local | 4.3B | 2.8 GB | Q4 | 262,144 |
| `Llama-3.2-3B-Instruct` | local | 3.2B | ~2.0 GB | Q4_K_M | 131,072 |
| `granite-4.0-micro` | local | 3B | 2.1 GB | Q4_K_M | 131,072 |
| Claude Opus 5.5 (`claude-opus-5-5`) | frontier baseline | — | hosted | — | — |

Notes:

- All local models run with a context length of 32,768 tokens and 1 parallel prediction slot ("Max Concurrent Predictions" in each model's default load settings). The other inference settings are LM Studio's defaults.
- 8B and 12B models were too resource-intensive for this machine, and 2B models couldn't do even the most basic tasks. That leaves the 3–4B range.
- Llama 3.2 3B was trained partly on the outputs of Llama 3.1 8B and 70B (distillation). It's included as a small model that learned from a much larger one, and it adds a fourth model family (Mistral, NVIDIA, Qwen, Meta).
- Llama turned out to be too weak to use: on the round 1 rerun it passed 0/72 train attempts, mostly looping until the timeout, which gives refinement nothing to learn from. From round 4, IBM's Granite 4.0 Micro takes its place in refinement (Gemma 3 4B was tried first, but in LM Studio it doesn't call tools, it only writes code in its reply). Llama's runs stay in `results/`.
- The local models run through Slicey's `server` backend: Claude Code pointed at LM Studio's Anthropic-compatible API. So they get the same agent loop, tools and system prompt as Opus. Slicey asks for reasoning, so models that support it (e.g. Nemotron) run with reasoning on.
- The frontier model runs through Slicey's Claude Code backend, not LM Studio. It's selected as `Opus 5.5` in Slicey's model list, and it runs on a Claude Code subscription, so there's no per-token bill.

#### Why one parallel slot

The benchmark runs one task at a time, so extra slots only cost time. LM Studio keeps a separate prompt cache per slot. With 4 slots, a request that lands on an unused slot has to process the whole prompt again: with the skills library in the prompt (about 11k tokens) that took 64 s, almost half a task's 150 s limit. A timed-out task can also keep generating on one slot while the next task starts on another, which slows both. With 1 slot, the prompt is processed once per run and every task reuses it.

## Repository structure

```
Slicey-LocalLLM/
├── runner/
│   ├── run_benchmark.py   # runs on your machine: loads tasks, sends each to Slicer, saves results
│   └── slicer_worker.py   # runs inside Slicer: resets the scene, prompts Slicey, waits, runs the check
├── checks/
│   ├── checkManager.py    # finds the check for a task id and runs it (CheckContext helpers)
│   ├── check*.py          # the checks, one file per category (checkLoad.py, checkSegment.py, …)
│   └── test_files/        # fixtures the prompts refer to (see test_files/README.md)
│       └── outputs/       # where tasks write files; emptied before every task
├── tasks/
│   ├── task_prompts.md    # the task prompts, one "### <id> — <title>" section each
│   └── tasks.json         # JSON version of the tasks
├── tools/
│   └── json_converter.py  # converts task_prompts.md to JSON
├── docs/
│   ├── workplan.md        # setup, model selection and benchmark plan
│   ├── tasks.md           # the candidate tasks and their intended checks
│   └── images/            # diagrams used in this README
└── results/               # one folder per run (see "Run output" below)
```

### How a task runs

1. `run_benchmark.py` reads the prompts. It replaces `{TEST_FILES}` with the absolute path to `checks/test_files`, so the model gets a full path.
2. For each task, it POSTs a short Python snippet to Slicer's Web Server (`/slicer/exec`). The snippet runs `slicer_worker.py` inside Slicer.
3. The worker prepares a clean starting point, then sends the prompt:
   - clears the scene;
   - empties `outputs/`;
   - switches to a new, empty DICOM database. Your own database is reopened when the task ends;
   - sets Slicey's shared folders to `checks/test_files/outputs` (read-write) and `checks/test_files` (read-only). Slicey lists the shared folders in its system prompt, so every model gets the same prompt. `outputs/` has to be writable: when the export path was in a read-only folder, Opus refused to save there. Your own list is put back when the task ends;
   - resets Slicey's conversation and its session token counter;
   - selects the model. Slicey's model list only shows the models of the selected backend (local server, Claude subscription, …), so the worker switches backends until the model is listed;
   - sends the prompt through `logic.sendUserMessage`.
4. It waits for Slicey's `turn_finished` event, for up to 150 s. On a timeout it cancels the turn and waits for Slicey to become idle again.
5. The worker runs the task's check from `checks/` against the scene. If the turn finished, the check decides `passed`. After a timeout the task still counts as failed, but the check runs anyway, once the turn has been cancelled, and its result is recorded separately as `passed_at_timeout`.
6. The worker reads the task's token usage from Slicey's session counters.
7. The worker then writes the scene as text for the Step 4 judge (see [Step 4](#step-4-unknown-tasks)), saves the scene as an `.mrb` file and copies Slicey's chat log for the task into the run folder, and returns the result to the runner. This happens after the check, because saving a scene can change the file paths the checks read.
8. The runner adds timing and run info, then appends one line to the run's `results.jsonl`.

### Run output

Each run gets its own folder, named after the model and the start time. A `/` in the model name becomes `_`.

```
results/qwen3-5-4b_2026-11-14T15-02-11/
├── results.jsonl              # one line per task attempt
├── failure_summary.json       # written later by pipeline/failure_summary.py (see "Building the library")
└── outputs/
    ├── task01_rep1_outp.mrb   # the scene the model left behind (open in Slicer: File → Load Scene)
    ├── task01_rep1_chat.md    # Slicey's chat log: the code the model ran, its errors and replies
    ├── task01_rep1_scene.txt  # the scene as text: what the Step 4 judge sees
    └── ...
```

The `.mrb` shows *what* the model produced, and the chat log shows *how* it got there. A scene is saved for every outcome except `worker_error`; for a timeout it's saved after the turn was cancelled. Each `.mrb` contains every file loaded into the scene, so runs add up quickly (about 7 MB for a task with MRHead).

### Result records

Each line of `results.jsonl` is one task attempt:

| Field | Meaning |
|---|---|
| `outcome` | `finished`, `timeout`, `slicey_error` (Slicey reported an error), `worker_error`, `request_error` or `code_error` (harness problems) |
| `passed` | `true` / `false` from the check; `null` if the task wasn't scored (no check, checker crashed, harness error) |
| `failures` | what the check found wrong, when `passed` is `false` |
| `passed_at_timeout`, `failures_at_timeout` | timeouts only: the check's result on the scene the model left behind. `passed` stays `false`, so `passed_at_timeout: true` means the work was right but the model didn't end its turn in time |
| `llm_s`, `wall_s` | time from prompt to end of turn, and total time for the task |
| `task_id`, `repeat`, `run_id`, `model`, `timestamp` | which attempt this was |
| `cancel_clean` | after a timeout: whether Slicey was idle again before the next task |
| `errors`, `checker_error` | error messages from Slicey or from the check, if any |
| `session_usage` | tokens the task used: `inputTokens`, `outputTokens`, `costUsd`, `costEstimateIncomplete` (see below) |
| `scene_file`, `chat_log` | the task's saved `.mrb` and chat log, relative to the run folder; `null` if saving failed |
| `scene_error`, `chat_log_error` | why saving the scene or copying the chat log failed (saving never changes the outcome) |
| `scene_text`, `scene_text_error` | the scene as text for the Step 4 judge, relative to the run folder, or why writing it failed |
| `skills_mode`, `skills_budget`, `skills_given`, `skills_opened` | how skills reached the model (see [Skills modes](#skills-modes)): the mode and budget, the skills put in the prompt whole, and the skill files the model opened itself (found in its chat log) |

#### Token usage

`session_usage` comes from Slicey's session counters, which are reset at the start of every task, so the numbers cover that task only. They're read after the turn ends, and for a timeout after it has been cancelled.

- **Local models** (agent backend through LM Studio): Slicey counts tokens only when the agent reports the end of a turn. A cancelled turn still reports its usage, so timed-out tasks have real counts too.
- **Claude Opus** (Claude Code backend): Slicey records the token counts that Claude Code reports.
- **Cost:** `costUsd` is `0` for every model. Local models aren't billed per token, and Opus runs on a Claude Code subscription. To compare costs, estimate them from `inputTokens` and `outputTokens` and the API price.
- **Harness errors** (`request_error`, `code_error`, `worker_error`) have no `session_usage` field, because no model ran.

## Running the benchmark

### Prerequisites

1. **3D Slicer 5.13** with the **Slicey** extension installed.
2. **Slicer's Web Server module** running on port **2016**, with the Slicer API (`/slicer/exec`) enabled.
3. **For the local models:** LM Studio with its local server running. The model name must match the one in Slicey's model list (local-server backend). The model doesn't have to be loaded by hand: with LM Studio's just-in-time loading, the first request loads it with the model's default load settings, so set the context length there.
   **For the Opus baseline:** Slicey connected to Claude Code, so `Opus 5.5` appears in Slicey's model list (Claude subscription backend). The worker switches the backend itself.
4. **[uv](https://docs.astral.sh/uv/getting-started/installation/)**, which manages Python and the packages for the scripts you start from a terminal (see [Python environment](#python-environment)).

Check that Slicer's exec endpoint is reachable:

```bash
curl -X POST http://localhost:2016/slicer/exec --data '__execResult = {"hello": 1}'
# -> {"hello": 1}
```

### Python environment

Run every command from the repo folder with `uv run` in front. The first one creates the environment (`.venv/`) and installs the packages from `uv.lock`, so there's nothing else to install.

**You don't have to activate the environment for `uv run`.** Activate it only if you want to leave out `uv run` and type `python runner/run_benchmark.py …`. You have to do that again in every new terminal:

| | macOS, Linux | Windows |
|---|---|---|
| Create it, if there's no `.venv/` yet | `uv sync` | `uv sync` |
| Activate | `source .venv/bin/activate` | `.venv\Scripts\activate` |
| Leave | `deactivate` | `deactivate` |

Code that runs inside Slicer (the worker, the checks, the live-mode watcher) uses Slicer's own Python, so it never needs this environment. Without uv, any Python 3.9 or newer with `requests` installed works too.

### Run

```bash
uv run python runner/run_benchmark.py                          # all tasks, default model
uv run python runner/run_benchmark.py --tasks 01-08            # only tasks 01 to 08
uv run python runner/run_benchmark.py --model nemotron-3-nano --tasks 01-08,11 --repeats 3
uv run python runner/run_benchmark.py --model "Opus 5.5" --tasks 01-40   # frontier baseline
uv run python runner/run_benchmark.py --help
```

| Option | Default | Meaning |
|---|---|---|
| `--model` | `qwen3-5-4b` | model name as shown in Slicey |
| `--file` | `task_prompts.md` | task file in `tasks/` (`.md` or `.json`) |
| `--tasks` | all | task ids, e.g. `01-08,11` |
| `--split` | none | run only `train`, `val` or `test` from `skills/splits.json` (not together with `--tasks`) |
| `--skills` | no skills | folder of skill files to put in Slicey's custom instructions, e.g. `skills/library` |
| `--repeats` | `1` | run each task this many times |
| `--skills_mode` | `full` | how the skills reach the model: `full`, `bm25`, `index` or `hybrid` (see [Skills modes](#skills-modes)); needs `--skills` |
| `--skills_budget` | none | max characters of whole skills in the prompt; needed for `bm25` and `hybrid`, e.g. `12000` |

All paths are worked out from the repo's own location, so you can run the runner from any folder. The run folder is printed at the start (`Run <model>_<timestamp> -> results/<model>_<timestamp>`). Each task is written to disk as soon as it finishes, so stopping with Ctrl+C keeps the results collected so far.

### Testing checks without a model

A check should fail on an empty scene and pass on a correct one. To test this, set up both by hand in Slicer's Python console and call the check directly:

```python
import runpy
run_check = runpy.run_path("<repo>/checks/checkManager.py")["run_check"]
slicer.mrmlScene.Clear(0)
print(run_check("01"))   # empty scene -> passed: False
```

## Phase 2: Skills library (in progress)

The baselines show what local models get wrong. Phase 2 tries to fix that with a **skills library**: short, reusable instructions written by the frontier model and given to the local models. A skill is a recipe for using Slicer, for example "save a node with `slicer.util.saveNode(node, path)` and check the return value". It isn't the answer to a specific task.

The goal is a library that lets local models solve most tasks on their own. When they meet something new, they call the frontier model once, and the answer becomes a new skill. The main risk is **overfitting**: skills that only work on the benchmark tasks they were written from. Most of the design below exists to prevent and detect that.

![Skills library pipeline](docs/images/skills_library.png)

### Step 1: Initial library build

- **Split the tasks:**
  - training 60%, validation 20%, test 20%;
  - split by task id, so every run of a task stays in the same set;
  - stratify, so each set contains every category (load, segment, export, …).

  The split is fixed once and never redrawn. Redrawing would let every task gradually shape the library.
- **Evaluate the training chats.** The frontier model reads the local models' failed chats next to Opus's successful ones for the same tasks. It sees where the local models went wrong (made-up APIs, path typos, faked outputs) and how the task should be done. It doesn't see the check code.
- **Draft skills** from those findings.
- **Generalization rewrite.** The frontier model rewrites each draft so it describes the general technique, not the task it came from. For example, "threshold Bone 300–800 in Benchmark CT" becomes "create a segment from a threshold range with …".
- **Leakage lint.** An automatic check that rejects any skill containing a fixture file name, node or segment name, or numeric value from the task prompts. It catches what the rewrite missed, and it runs after the rewrite because the rewrite could reintroduce such details. A rejected skill goes back to drafting.
- The skills that pass make up **library v1**.

### Step 2: Refinement

Each round:
1. Run the local models with the current library on the training and validation tasks.
2. The frontier model reads **only the training chats** and edits the skills. Validation tasks contribute their scores, never their chats. That way the validation score stays an honest measure of generalization.
3. Rewrite and lint the edited skills, as in Step 1.
4. **Gate:** keep the round's edits only if the validation score goes up and no task that passed before now fails. Otherwise revert to the previous version. The round's edits are judged together, because skills affect each other.

Each kept round is a new library version (v1, v2, …), tagged in git as `skills-v1`, `skills-v2`, …. Each round's runs go in their own folder (see [Refinement output](#refinement-output)). Stop when the validation score stops improving.

### Step 3: Evaluation

- **The library is frozen** as the git tag `skills-final` (library v2 + `discover_slicer_api`; see [`results/part2/refinement_summary.md`](results/part2/refinement_summary.md)). From here on, nothing changes it.
- **The test split hasn't influenced the library at all.** Before any test run, it was extended from 8 to 16 tasks with **tasks 41–48, written after the freeze**, so they can't have been designed around the skills. Their checks were tested in Slicer: each fails on an empty scene and on typical near-misses, and passes on a correct scene. Opus without skills passes all 48 attempts (16 tasks × 3).
- **Conditions**, one folder each in `results/part3/<condition>/test_runs/`:
  - `no_skills`;
  - `v1`: the Step 1 library, `--skills skills/library_version/skills-v1`;
  - `final_skills`: `--skills skills/library_version/skills-final`.

  Later conditions (retrieval, Step 4's skills) are added as new folders.
- **Models:** qwen, mistral and nemotron in every condition, and Opus as the ceiling. Granite, llama and larger models can be added later as extra runs: each model is compared only with itself, so adding one never changes the others' results.
- **Each task runs 3 times.** Local models vary a lot between runs, so report the average and the spread, not a single result.
- **Every record says** which library it used (`skills_hash`, `skills_version`) and on which computer (`machine`). The 150 s timeout depends on hardware, so a model's conditions should all run on the same computer.
- **Report results separately** for models whose chats were used to build the library and for models that weren't. The second group shows whether the skills transfer to other models.

### Step 4: Unknown tasks

This is how the library is meant to keep growing in use. An unknown task here means a new *kind* of request that no skill covers, not just a new task set. It works in two modes: a new task in `tasks/` (benchmark), or live use in Slicey. Neither needs a hand-written check: a judge grades the attempts (step 5).

1. **Try.** The local model tries the request with the library.
2. **Detect.** The detector answers one question: did the attempt fail? It reads the chat log (timeouts, a failing last call, errors) and, in live use, a "Wrong result" button. It calls no model. A failure is escalated only if:
   - **the model is strong enough to benefit.** Each model has a profile: its pass rate on tasks the library covers, from its benchmark runs. Below a threshold (20% to start), a skill can't help it, so its failures aren't escalated. In use, the ledger also counts how often a model's escalations fail verification. After repeated failures, it stops escalating for that model. That way a new model with no benchmark runs gets a profile from evidence.
   - **it's new:** no similar request was escalated before;
   - **there are frontier calls left in the frontier-call budget,** e.g. at most N per day. This caps how often the frontier model is called. It isn't the *skills budget* used by retrieval, which caps how many characters of skills go into the local model's prompt.

   **Known gap:** a quick answer that is wrong but shows no failure signal (no errors, no timeout) isn't caught on the first attempt. This happened on tasks 53, 59 and 64 and in the first live test. In live use, the user's "Wrong result" button catches it.
3. **Frontier solves it.** In benchmark mode the local model first gets 3 more tries with the library; if it passes 2, the failure was chance and nothing more happens. Otherwise the scene is restored to its state before the request, Slicey switches to the frontier model, and the same request is sent again, **without** the library, so the skill is written from a clean solution. In live use, this is how the user's task gets done.
4. **Write a skill.** The frontier model gets the failed local chat, its own working chat and the library, and adds or updates exactly one skill. It also names the skill's category: an existing one if it fits, otherwise a new one, since unknown tasks can be new kinds of task. It goes through the generalization rewrite and the lint, like in Steps 1 and 2. The new skill is tried in a copy of the library; `skills/library/` only changes once it's accepted.
5. **Verify with the local model.** The scene is restored again and the **local model** reruns the request with the new skill. The frontier model passing isn't enough: the skill has to be usable by a small model. It's kept at 2 of 3 passes; otherwise it goes back to the frontier model once, then it's dropped.

   Every attempt in steps 3 and 5 is graded by a **judge**: a separate Claude call (Sonnet, no tools) that gets the request and a text description of the final scene (the scene's XML plus voxel counts, segment details, markup points, table rows and the files in `outputs/`), and answers pass, fail or can't tell. It sees no chat, so it judges what the model did, not what it said. "Can't tell" or a failed call never counts as a pass, and an attempt without any verdict ends the escalation as `infra`. Live requests can still be marked wrong by the user.
6. **Regression check.** After every few accepted skills, a validation run judged by the gate (the Step 2 rule). A batch that breaks something is removed.

#### Benchmark mode and live mode

**Benchmark mode** (`run_tasks.py`, working) runs new tasks from `tasks/task_prompts.md`. The local model tries each task once, and the detector reads its chat log. On an escalation, the local model first gets 3 more tries; if the judge passes 2, nothing was missing and it stops. Otherwise Opus runs the task without the library and must pass. Claude then writes or updates one skill from the failed local chat and Opus's chat, and the local model runs 3 more times with that skill. If 2 pass, the skill goes into `skills/library/`. If not, Claude revises it once with the new failed chat, and if that fails too it's dropped. No scene has to be restored: the worker clears the scene and `outputs/` before every run, so every try starts from the same empty scene.

**Live mode** (`watcher.py`, working) is the same loop around a real user in Slicey. The user starts it once per Slicer session (`live.py start`, which sends the start to the open Slicer's Web Server, like the runner) and works in Slicey's chat as usual. The watcher listens to Slicey's events and adds a "Wrong result" button and a status line to the Slicey panel; Slicey itself isn't changed. It puts the library after the user's own custom instructions, but only when no chat session is open, i.e. at the first message of a new chat: in an open chat, Slicey would paste the whole changed context (about 50,000 characters) into the next message. Closing Slicer, or `live.py stop`, puts the user's own instructions back.

The user is waiting, so the order of the loop changes:
1. Before each request, the watcher saves the scene as a snapshot (`.mrb`).
2. The local model answers. A failure is noticed by the detector (the user is then asked "Retry with a Frontier Model?") or by the user pressing "Wrong result".
3. The watcher keeps the current scene, restores the snapshot and sends the request to Opus again in the same chat, without the library and with a note that the scene was reset. This is what the user gets. Then Slicey switches back to the user's model and library.
4. Everything else runs in the background, so the user can keep working. A job process (`live_worker.py`) starts a hidden second Slicer (`background_slicer.py`, with its own temporary settings) and runs the benchmark-mode steps there. The judge checks Opus's result first, then come the 3 before runs from the snapshot, the skill, the after runs and one revision. The local runs wait until the user hasn't sent a Slicey prompt for 2 minutes, so they rarely share LM Studio with the user's requests. An accepted skill reaches the user at their next new chat.

A request in the middle of a chat gets the earlier chat in front (Slicey's own format, without tool results, last 8,000 characters) for the background runs, the judge and the skill writer; skills are still picked by the request alone. Limits: only one watcher can run at a time.

Count the frontier calls per request. That's the cost metric: as the library grows, it should fall toward zero.

**Checking the judge against the checks.** Before Step 4 relied on it, the judge graded 80 saved scenes from Steps 2 and 3 that have a check result (finished attempts of tasks that write no files): 40 from odd task ids, used to tune `judge.md` and the scene text, and 40 from even task ids, graded once at the end. It agreed with the check on 40/40 and 40/40, with no false passes. Tuning found one gap: the scene text didn't say which representations a segmentation has (e.g. a closed surface); that was fixed before the final set. Limit: the failed scenes were clear failures (empty scenes, duplicates, wrong names, types or layouts); none was only slightly off, e.g. grown by 3 mm instead of 2.

**First escalation** (`results/part4/esc-0001/`, task 51, qwen): the first attempt timed out, the 3 before runs failed (0/3), Opus solved it in 5 s, and the new skill `switch_view_layout` passed 3/3 after runs (17–21 s each), so it was added to the library.

**So far** (`results/part4/escalations.jsonl`, qwen):
- Tasks 51–64 in benchmark mode gave **8 accepted skills**, 1 not verified (task 52) and 2 `infra` (task 64, before the judge saw the input files). The first attempts at tasks 53, 59 and 64 were quick wrong answers that the detector let through.
- The **first live escalation** (`esc-0018`, a color legend shown only in the Red view) went from 0/3 before runs to 3/3 with the new skill `show_color_legend_in_views`. The same request then passed on the first try.

**Calibrating the detector on the Step 2 runs.** The detector's rules are chosen on runs that already exist, because they're the only attempts where the right answer is known. There are 1,533 attempts with chat logs and check results from 5 models. Validation tasks 16, 26 and 35 are known missing-skill failures: no skill covers them, and Opus solves them. The other failures happened with a skill available, so they show model weakness. This lets a rule be tested before any frontier call is paid for, without Slicer or LM Studio. The limit is that the missing-skill label rests on only 3 tasks.

First result: the signals separate passed from failed attempts clearly (1 call and no errors, vs 3–4 calls, errors and mostly a timeout). Matching the request against the skills (BM25) doesn't tell a missing skill apart either, because uncovered requests share their words with nearby skills. Within one model, a failure on an uncovered task looks the same as one on a covered task, so no rule on a single attempt can tell a missing skill from model weakness. Between models, weakness is clear. Pass rates on covered tasks are qwen 71%, mistral 60%, nemotron 39%, granite 14% and llama 2%. Llama also has syntax errors in about 80% of its failures, against about 10% for the others. So weakness is judged per model, not per attempt, and whether a skill was really missing is shown by verification: if the local model passes with the new skill, it was.

### Code structure

Slicey has a **Custom instructions** setting, which it appends to the system prompt. The worker puts the skills there for each task, the same way it sets the shared folders. So Phase 2 doesn't need any changes to Slicey.

```
Slicey-LocalLLM/
├── runner/
│   ├── run_benchmark.py   # + --skills, --split, --skills_mode, --skills_budget
│   └── slicer_worker.py   # + sets skills as custom instructions, writes the scene text
├── skills/
│   ├── splits.json        # frozen task split (test extended once, before any test run)
│   ├── library/           # one .md per skill, e.g. load_data_file_with_slicer_util.md
│   ├── library_version/   # tagged libraries exported for benchmarking: skills-v1/, skills-final/
│   └── prompts/           # instructions for the frontier model
│       ├── draft_skills.md            # build.py: evidence -> draft skills
│       ├── refine_skills.md           # refine.py: training failures -> skill edits
│       ├── escalate_skill.md          # Step 4: failed local chat + frontier chat -> one skill
│       ├── judge.md                   # Step 4: request + scene text -> pass, fail or can't tell
│       └── generalization_rewrite.md  # build.py, refine.py, Step 4: draft skills -> general skills
└── pipeline/              # diagram box(es) each file implements:
    ├── split.py           # Step 1 "Setup"
    ├── library.py         # "Skills library V1": load, render, save skills; the index for skills modes
    ├── retrieve.py        # skills modes: which skills go into the prompt (BM25), see Skills modes
    ├── lint.py            # "Leakage lint" / "Lint" (Steps 1, 2, 4)
    ├── failure_summary.py # "training chats" (Step 1), "Setup b" (Step 2)
    ├── llm.py             # every "frontier model" box calls Claude through this
    ├── build.py           # Step 1 "Evaluate", "drafts skills", "Generalization rewrite"
    ├── refine.py          # Step 2 "edits the skills", "Generalization rewrite", "Version each round"
    ├── gate.py            # Step 2 "keep this round's edits … otherwise revert"
    ├── step3-eval/evaluate.py  # Step 3 "Compare against no skills": scores and compares finished runs
    ├── metrics.py         # the scores gate.py and evaluate.py compare
    └── step4-autoskill/   # Step 4, the unknown-task loop (see Step 4 below)
```

**Runner changes**

| File | Change |
|---|---|
| `run_benchmark.py` | `--skills <folder>` picks the skills folder for the run (default: no skills). `--split train\|val\|test` runs only that split's tasks; it can't be combined with `--tasks`. Every result records the skills folder (`skills`), a hash of the library's content (`skills_hash`, the same wherever the folder is), the matching `skills/library_version/` name (`skills_version`, e.g. `skills-final`), and the computer it ran on (`machine`). `--slicer_url` sends the tasks to another Slicer (default `http://localhost:2016`); live mode uses it for its background Slicer. `--timeout` sets the seconds per attempt (default 150); live mode gives its background runs twice the local model's own turn time, within 150–600 s. |
| `slicer_worker.py` | Puts the skills into Slicey's custom instructions before the prompt (the whole library, or what the skills mode picks), and restores your own instructions afterwards. In `index` and `hybrid` mode it also shares the skills folder read-only, so the model can open skill files. Every result records the length of the injected text (`skills_chars`). After each task it writes the scene text for the Step 4 judge. A task with a `start_scene` (an `.mrb`, used by live mode) starts from that scene instead of an empty one. |

**`skills/`: data**

| Path | Contents |
|---|---|
| `splits.json` | Which task ids are in training, validation and test. Written once by `split.py`. Training and validation never changed. The test split was extended once, with tasks 41–48 on 2026-12-13, before any test run (the `extended` field). Tasks 49 and 50 are realistic requests without checks, kept for Step 4 and not in any split. So are tasks 51–66, Step 4's new tasks: 51–57 add new techniques, and 58–66 are look-alikes of the validation and test tasks that no skill covers (same technique, different details), so those splits stay held out. Step 4 never runs the validation or test prompts themselves. |
| `library_version/` | Copies of tagged libraries (`skills-v1/`, `skills-final/`), exported with `git archive <tag> skills/library \| tar -x -C skills/library_version/<tag> --strip-components=2`. Benchmarks point `--skills` here, so `skills/library/` can keep changing. Never edit them: `skills_hash` would no longer match the tag. |
| `library/` | The skills, one Markdown file each. A short header gives the `name`, a one-line `description`, the `category` and the training tasks it came from (`sources`). The body is the recipe itself. The library is versioned with git tags (`skills-v1`, `skills-v2`, …), so any result can be traced back to the exact library it ran with. |
| `prompts/` | The instructions given to the frontier model, with placeholders the pipeline fills in. `build.py` uses `draft_skills.md` and `generalization_rewrite.md`; refinement will get its own. Keeping them as files means they're versioned and can be reviewed like the skills. |

**`pipeline/`: the files by step**

Each table lists the files a step of the diagram uses, in the order they run. A file used again in a later step is described where it first appears.

#### [Step 1: Initial library build](#step-1-initial-library-build)

| File | Diagram box | What it does |
|---|---|---|
| `split.py` | Setup | Makes the stratified 60/20/20 split by task id and category, and writes `splits.json`. |
| `failure_summary.py` | Training chats | Summarises one run's failures. It reads `results.jsonl`, keeps **only training tasks** (from `splits.json`), and lists the ones that didn't pass every repeat, with their outcome, check failures and chat log path. Harness errors are listed separately, since they aren't model failures. Writes `failure_summary.json` into the run folder and calls no model. |
| `build.py` | Evaluate the training chats, Frontier model drafts skills, Generalization rewrite | Reads the `failure_summary.json` of one or more local-model runs and of a reference run (Opus) and groups the failed training tasks by category. For each category it runs the three steps of the diagram: **draft** (`draft_skills.md` with the task prompts, the trimmed failed chats, the reference model's passing chats and the current library), **generalization rewrite** (`generalization_rewrite.md` with only the drafted skills, not the evidence, so nothing can be copied from it) and **lint**. Skills that pass are saved to `library/`. Skills that fail go back to drafting with lint's problems, up to 2 rounds; whatever still fails is kept in the build folder. All calls go through `llm.py`. It only gets training tasks, so it can't pass validation or test chats to the frontier model by accident. |
| `lint.py` | Leakage lint | The leakage lint. A skill is rejected if its `sources` aren't all training tasks, or if it contains a task id (`task 34`, `check_05`), a file or folder name from `checks/test_files`, an absolute path, 6+ words copied from any task prompt (at least 3 of them real words, so runs of numbers don't count), a node or segment name the prompts ask for, or a number from the prompts. Every problem says which string matched. Generic Slicer words (`Sagittal`, `Bone`, …) and small integers are allowed. `uv run python pipeline/lint.py` lints the whole library and exits with 1 if any skill fails. |
| `library.py` | Skills library V1 | Loads and saves skill files, and renders the library into the text that goes into the system prompt. Small models degrade with long prompts, so the worker records the length of that text with every result. |
| `llm.py` | every "frontier model" box | The only place that calls the frontier model: `ask(prompt)` returns Claude's reply as text. Models are named by full id (`claude-opus-5-5`; the judge uses `claude-sonnet-5-5`), not by alias, so results don't change when Claude Code moves an alias to a newer model. `find_claude()` finds Claude Code on `PATH`, in the usual install folders or bundled with the Agent SDK, so it also works from a Slicer started from the Dock. It uses `claude -p` (Claude Code without the interactive session), so the calls run on the Claude Code subscription like the Opus baseline. Claude runs with no tools, MCP servers or user settings, in an empty temporary folder, so it can't read the repo (the checks, or the validation and test prompts) and only sees what the prompt contains. `ANTHROPIC_API_KEY` is removed from its environment, so a key in your shell is never billed. Switching to the API would only change this file. |

#### [Step 2: Refinement](#step-2-refinement)

| File | Diagram box | What it does |
|---|---|---|
| `refine.py` | Setup a and b, Frontier model edits the skills, Generalization rewrite, Version each round | The loop. Each round: run the benchmark on training and validation tasks, run `failure_summary.py` on the training run, have the frontier model edit the skills from those training chats, rewrite and lint them, run again, and ask `gate.py` whether to keep the edits. A kept round is committed and tagged as the next version. A rejected one is reverted. Stops when the validation score stops improving. |
| `failure_summary.py` | Setup b | Same as in Step 1, on the round's training run. |
| `lint.py` | Lint | Same as in Step 1. |
| `gate.py` | Keep this round's edits … otherwise revert | Compares two runs task by task. Returns keep or revert, and lists any task that passed before and now fails. |
| `metrics.py` | the validation score the gate compares | Summarises results: pass rate as average and spread over repeats, tool-call success rate, faked outputs, frontier calls per task. |

#### [Step 3: Evaluation](#step-3-evaluation)

| File | Diagram box | What it does |
|---|---|---|
| `step3-eval/evaluate.py` | Compare against no skills | Scores finished runs; it never starts one, so it can score any benchmark. Each `--group LABEL FOLDER` is a condition (one run per model); `--compare A:B` gives, per model and in total, A's passes minus B's, which tasks got better or worse, and the time and timeout differences. Warns about infra errors, missing attempts and groups that mixed libraries. Writes `report.md` and `report.json` with `--out`. The runs themselves are started with `run_benchmark.py`. |
| `metrics.py` | Compare against no skills | Same as in Step 2, for the final results. |

#### [Step 4: Unknown tasks](#step-4-unknown-tasks)

Step 4's code is in `pipeline/step4-autoskill/`. Its results go in `results/part4/`.

```
pipeline/step4-autoskill/
├── signals.py      # chat log + record -> numbers: tool calls, errors by kind, error streak, timeout
├── calibrate.py    # signals for every attempt in given run folders, compared per label and model
├── detector.py     # attempt -> failed or not; failure + model profile + ledger -> ok, skip or escalate
├── ledger.py       # escalations.jsonl: every decision; frontier-call budget, no repeat escalations
├── escalate.py     # before runs -> frontier redo -> write skill -> lint -> verify with the local model
├── run_tasks.py    # benchmark mode: new tasks through the runner, the detector and escalate.py
├── scene_text.py   # runs inside Slicer: the open scene as text for the judge
├── judge.py        # request + scene text -> verdict, through Claude (Sonnet)
├── tune_judge.py   # compares the judge with the checks on saved scenes
├── watcher.py      # live mode, inside the user's Slicer: snapshots, detector, buttons, Opus redo, job process
├── live.py         # live mode from the terminal: start/stop the watcher in the open Slicer
├── slicey_user.py  # live mode's test user: the slicer-researcher agent chats with Slicey through it
├── live_worker.py  # live mode's job process: runs escalate_live in the background
└── background_slicer.py  # startup script of the hidden second Slicer for the job process's local runs

results/judge_tuning/
└── tune/ final/        # picked.jsonl, scenes/NNN.txt, one judged_<time>.jsonl per judge round

results/part4/
├── calibration/        # calibrate.py's report (calibration.md, calibration.json)
├── escalations.jsonl   # the ledger: one line per decision (ok, skip or escalate), with its check result and outcome
├── requests/           # run_tasks.py's single runs, one per task
├── esc-0002/           # one folder per escalation, named after its ledger id
│   ├── before/         #   3 local runs with the library (each run folder also has judge.jsonl: the verdicts)
│   ├── frontier/       #   the frontier model's run without the library
│   ├── esc-0002_t1_r1_* #  skill and rewrite prompts and replies (t = try, r = lint round)
│   ├── library1/ library2/ # the library copy with each try's skill, used by its after runs
│   ├── after1/ after2/ #   3 local runs per try (the second try is the one revision)
│   └── skill.json      #   the accepted skill
├── live/               # live mode
│   ├── requests/<time>/ #  one per user request: chat.md, snapshot.mrb (only the latest is kept)
│   ├── esc-0018/       #   like esc-0002, plus job.json, local_result.mrb (the scene before the redo),
│   │                   #   frontier/ (Opus's chat and scene text) and task.json (the background runs' task)
│   ├── background_chats/ # the hidden Slicer's chats
│   └── live_worker.log, background_slicer.log
└── regression/         # validation runs after each batch of skills, with gate.json (not written yet)
```

Every decision gets a ledger id, so only some ids have a folder.

| File | Diagram box | What it does |
|---|---|---|
| `signals.py` | the local model fails | Reads one attempt's chat log and record and returns numbers only: calls, Python calls, errors, error kinds (unknown API, syntax, file, other), the longest error streak, `dir()` lookups, whether the last call worked, timeout, time and output tokens. It never sees whether the attempt passed. |
| `calibrate.py` | — | Computes the signals for every attempt below the given folders, labels each one (passed → ok; failed on an uncovered task → escalate; other failures → suspect) and prints the signals' medians per label and per model. `uv run python pipeline/step4-autoskill/calibrate.py --runs results/part2 --uncovered 16,26,35 --out results/part4/calibration` |
| `detector.py` | is it a failure, is it worth escalating | `failed(signals)` says whether an attempt failed. `should_escalate` then checks, in order: the model's profile (its pass rate with the library, at least 20%), a similar request escalated before, 3 failed verifications in a row for the model, and the daily budget of 50 frontier calls. The thresholds are constants at the top of the file. |
| `ledger.py` | — | Reads and writes `escalations.jsonl`. Every decision gets an id (`esc-0001`, …) and is updated in place as the escalation goes on. An escalation that ended as `infra` doesn't block a retry of similar requests. A lock file (on macOS, Linux and Windows) lets live mode's two processes write it safely. |
| `escalate.py` | the frontier model solves it, writes a skill, verify, add to library | The escalation of one ledger entry. `judge_run` grades each run's attempts with the judge (timeouts fail without a Claude call) and writes them to the run's `judge.jsonl`, with the check's result kept as `checks_passed`. Writes the result (`not_needed`, `frontier_failed`, `skill_rejected`, `accepted`, `not_verified`, `infra`, …) into the ledger, and saves an accepted skill into `library/`. Reuses the Step 1 and 2 code: the refine reply format, the rewrite and `lint.py` (which accepts escalation ids as `sources`). Lint blocks a new skill with an existing name; a new skill that only overlaps an existing one is avoided by the prompt alone (Claude sees the whole library and is told to update instead). Benchmark mode (`escalate`) and live mode (`escalate_live`) share the skill-writing and verification part (`skill_loop`). |
| `watcher.py` | the user's request, the "Wrong result" button | Runs inside the user's Slicer. It snapshots the scene before each request, logs every finished turn with the detector's decision (`"mode": "live"`), and shows "Wrong result", "Retry with a Frontier Model?" and a status line. It does the Opus redo, writes `job.json`, and starts the job process with the first job. That process's local runs only start after 2 minutes without a Slicey prompt. Unfinished jobs are queued again at the next start. |
| `live.py` | — | `uv run python pipeline/step4-autoskill/live.py start\|stop`: starts or stops the watcher in the open Slicer through its Web Server (`--slicer_url`, default port 2016). |
| `slicey_user.py` | — | What the `slicer-researcher` agent uses to play a user: `say`, `wait`, `scene`, `new_chat`, `wrong`, `retry`, `dismiss`, `status` and `pause`, sent to the open Slicer like `live.py`'s commands. Every step is logged in `results/part4/live/user_sessions/<date>.jsonl`. |
| `live_worker.py` | verify, add to library | The job process, started by the watcher with Slicer's own Python. It takes jobs and pause/go messages on stdin, sends progress and results back on stdout (one JSON object per line), and runs `escalate_live` with a hidden second Slicer. It quits at once when the watcher goes away; an interrupted job keeps no outcome and is redone. |
| `background_slicer.py` | — | The hidden second Slicer's startup script. Temporary settings (the user's are never touched), Slicey set up from the user's server and models, a Web Server with exec only on `127.0.0.1`, and it exits when the job process is gone. |
| `scene_text.py` | — | Run inside Slicer (by the worker and the watcher). Returns the scene's XML without saving a file, plus what the XML lacks: volume sizes and value ranges, each segment's voxels, volume, centre, color and face-connected component sizes (so the judge can check island removal), a segmentation's representations, markup points in RAS, table rows, and the files in `outputs/` (small text files with their content). Given the request, it also adds "Input files": the same facts for each file the request names, read from disk into a separate scene, as the state before the request (e.g. which islands an edit should have removed). |
| `judge.py` | verify | `judge(request, scene_text)` fills `skills/prompts/judge.md` and asks Claude through `llm.py`. Returns `{passed, reason}`; `passed` is `None` with an `error` when the judge can't tell or the call fails. Optional checkpoints (for multi-step tasks, planned) each get a verdict, and one failed checkpoint fails the task. |
| `tune_judge.py` | — | Compares the judge with the checks (see [Running Step 4](#running-step-4)). |
| `run_tasks.py` | the local model tries it | Runs each given task once with the library, lets the detector decide, logs the decision with the check result (which the decision doesn't use, so the ledger also shows how good the detector was), and calls `escalate.py` when needed. |
| `lint.py` | Lint | Same as in Step 1. |

The new skills are tagged per accepted batch, `skills-s4-01`, `skills-s4-02`, …, starting from the library frozen in Step 3.

#### Skills modes

The whole library (about 39,000 characters in `skills-final`, about 53,000 with Step 4's skills) is long for small models. `--skills_mode` chooses how the skills reach the model (`pipeline/retrieve.py`, called by the worker):

| Mode | What goes into the prompt |
|---|---|
| `full` (default) | the whole library; Steps 1–3 and Step 4's escalations use this |
| `bm25` | the skills that best match the task prompt (BM25), whole, up to `--skills_budget` characters. The test-file path is replaced by `{TEST_FILES}` before matching, so the path's words don't count |
| `index` | only an index: each skill's name and description. The skills folder is shared read-only, and the model opens the skills it needs with `read_text_file` |
| `hybrid` | `bm25`'s skills whole, plus the index of the rest. A skill that's already in the prompt isn't listed again in the index |

Only new runs use the other modes, so no earlier result changes. They're still being compared on the validation tasks; nothing is decided yet.

### Building the library

**1. Summarise the failures of each baseline run.** This writes `failure_summary.json` into the run folder:

```bash
uv run python pipeline/failure_summary.py --run_id qwen3-5-4b_2026-11-26T23-28-28
uv run python pipeline/failure_summary.py --run_id "Opus 5.5_2026-11-29T12-34-07"   # the reference run too
```

**2. Check the prompts without calling Claude.** `--dry_run` writes one filled-in prompt per category to `results/build_dry_run/`:

```bash
uv run python pipeline/build.py --run_ids <local runs...> --reference_run "Opus 5.5_2026-11-29T12-34-07" --dry_run
```

**3. Build: `load` first, then the other categories.**

```bash
uv run python pipeline/build.py --run_ids <local runs...> --reference_run "Opus 5.5_2026-11-29T12-34-07" --categories load
uv run python pipeline/build.py --run_ids <local runs...> --reference_run "Opus 5.5_2026-11-29T12-34-07" --categories export measure segment view
```

`<local runs...>` are the run folder names of the local models, separated by spaces. Each category takes two Claude calls (draft and rewrite), plus two more per extra round, and each call sees the skills already in the library, so it doesn't write them again. Almost every task starts by loading data, and in the baselines most tasks failed at that step. If another category ran before `load`, it would write its own loading skill under a different name. Lint only rejects a duplicate with the same file name, so the library would end up with several overlapping loading skills. Running `load` first means the loading skills are written from the loading evidence, and every later category sees them.

**4. Check the result**


#### Build output

Each build (each `build.py` call without `--dry_run`) gets its own folder:

```
results/build/<timestamp>/
├── load_r1_draft_prompt.md     # round 1: the exact draft prompt sent to Claude
├── load_r1_draft_reply.txt     # Claude's raw reply (saved before parsing, so nothing is lost if parsing fails)
├── load_r1_rewrite_prompt.md   # round 1: the drafts sent to the generalization rewrite
├── load_r1_rewrite_reply.txt
├── load_r2_draft_prompt.md     # round 2, only if some skills failed lint: the redraft, with lint's problems
├── ...
└── rejected/
    └── <skill name>.json       # a skill that still failed lint after the last round, with its problems
```

Skills that pass lint go straight into `skills/library/`. The build folder is the record of how they were made: which prompt, which reply, and what was rejected. The two steps above produce two build folders.

#### Refinement output

The library stays in one folder, `skills/library/`, and its versions are git tags. A run's records don't say which version they used, so each round's runs get their own folder. It's one folder per round, not per version, because a rejected round still has runs to keep:

```
results/part2/
├── round0/                  # library skills-v1
│   ├── train_runs/          # evidence for round 1
│   └── validation_runs/     # the score the first gate compares against
├── round1/                  # the candidate made in round 1
│   ├── build/               # refine prompts and replies
│   ├── train_runs/
│   ├── validation_runs/
│   └── gate.json            # keep (tagged skills-v2) or revert
├── round2/
│   └── ...
└── no_skills/
    └── validation_runs/     # validation without skills, for comparison
```

If a round is kept, the next round refines from its `train_runs` and is gated against its `validation_runs`. If it's rejected, the library goes back to the previous tag, and the next round starts again from the last kept round's folders.

#### Round 1 rerun

After round 3, two measurement problems were fixed: Claude Code's attribution header made LM Studio reprocess the whole system prompt the first time each kind of task prompt appeared (50–90 s of the 150 s limit), and the first task of each run paid the same cost on a cold cache (now a warm-up request). A hand-written skill, `discover_slicer_api`, was also added. It's the only skill not written by the pipeline: it teaches finding an API with one filtered `dir()` call instead of guessing names, and its sources are the training tasks with the most "has no attribute" errors (18, 25, 38). Its examples avoid layout and effect names, so they can't give away validation tasks 14, 16 and 26.

Round 4 is the first round under the new setup, so round 1's runs were redone with library v2 + `discover_slicer_api`. The new runs are in `round1/train_runs/` and `round1/validation_runs/`; the originals are in `round1/*_old_settings/`. `round1/build/` and `round1/gate.json` are from the original round 1, so the totals in `gate.json` refer to the old runs. Round 4's gate scores the new runs itself(it uses run_gate to score the runs from the folders not gate.json)

### Running Step 3

**1. Run each condition**, one run per model, on the test split. A run is written to the top of `results/`; check it, then move it into its condition's folder:

```bash
uv run python runner/run_benchmark.py --model qwen3-5-4b --split test --repeats 3 --skills skills/library_version/skills-final
uv run python runner/run_benchmark.py --model qwen3-5-4b --split test --repeats 3
mv results/qwen3-5-4b_<timestamp> results/part3/final_skills/test_runs/
```

The first command is the `final_skills` condition, the second (no `--skills`) is `no_skills`.

**2. Score and compare.** `evaluate.py` only reads finished runs, so it needs neither Slicer nor LM Studio:

```bash
uv run python pipeline/step3-eval/evaluate.py \
  --group no_skills    results/part3/no_skills/test_runs \
  --group final_skills results/part3/final_skills/test_runs \
  --compare final_skills:no_skills --out results/part3/report
```

- `--group LABEL FOLDER`: a condition. You choose the label; the folder holds one run per model. Repeat it for each condition.
- `--compare A:B`: A minus B, per model and in total. It can be repeated. Without it, every group is compared with the first.
- `--out`: writes `report.md` and `report.json`. Without it, the report is only printed.

Models that are in only one group are listed but not compared.

### Running Step 4

Never start these while a benchmark runs: they share Slicer and `outputs/`, and an escalation edits `skills/library/`.

**1. Check the detector on finished runs (no Slicer, LM Studio or Claude).** `detector.py` prints how many failures `failed()` catches (recall) and how many of its alarms are real (precision):

```bash
uv run python pipeline/step4-autoskill/detector.py results/part2
uv run python pipeline/step4-autoskill/calibrate.py --runs results/part2 --uncovered 16,26,35 --out results/part4/calibration
```

To tune it, change the constants at the top of `detector.py` (`ERROR_LIMIT`, `MIN_PASS_RATE`, …) and run both again. On all Step 2 runs (1,603 attempts, round 5 included), `failed()` catches 90% of failures with 98% precision.

**2. Check the judge on saved scenes.** Needs no LM Studio, but each set makes 40 Claude (Sonnet) calls, about 5 minutes. The first run of a set picks its scenes and rebuilds their scene texts in a separate headless Slicer (your open Slicer isn't touched); later runs reuse both and only ask the judge again:

```bash
uv run python pipeline/step4-autoskill/tune_judge.py tune    # odd task ids: rerun after each edit of judge.md
uv run python pipeline/step4-autoskill/tune_judge.py final   # even task ids: run once, at the end
```

It prints every disagreement with the judge's reason, then the counts (agree, false pass, false fail, no verdict). False passes matter most.

**3. Run new tasks.** The tasks only need a prompt in `tasks/task_prompts.md`. Slicer with Slicey and LM Studio's server must be running, as for a benchmark, and Claude Code must be logged in (the Opus run goes through Slicey's Claude backend, the judge and the skill writing through `claude -p`):

```bash
uv run python pipeline/step4-autoskill/run_tasks.py --model qwen3-5-4b --tasks 51 52 53
```

`--profiles` sets the runs the model profiles come from (default: `results/part3/final_skills/test_runs`), and `--ledger` sets another ledger file, e.g. for a trial. It prints one line per task and a total, e.g. `3 tasks: 1 ok, 0 skip, 2 escalated (frontier calls 2, accepted 1)`. An escalation takes about 20–40 minutes.

**4. Check the result.** Each line of `results/part4/escalations.jsonl` has the decision and its reason, the check result if the task has one (`passed`, otherwise `null`), and, for an escalation, the `outcome`, the before and after scores (the judge's) and the skill. An accepted skill is already in `skills/library/`: review it, then commit and tag the batch. Running the same tasks again should not call the frontier model, unless the escalation ended as `infra`.

**5. Live mode.** Needs the same as step 3, plus Slicer's Web Server module running with exec on in the Slicer you work in. Stop the watcher before running a benchmark in that Slicer, or it treats the benchmark's tasks as your requests. Start it once per Slicer session:

```bash
uv run python pipeline/step4-autoskill/live.py start
uv run python pipeline/step4-autoskill/live.py stop
```

- **Start a new chat** after `start`; the library goes in at its first message (the status line says when it waits for one).
- When an answer is wrong, press **Wrong result** (or **Retry** when the watcher asks). Opus redoes the request in your chat, which takes 1–3 minutes.
- The skill check then waits until you haven't sent a Slicey prompt for 2 minutes. Other work in Slicer is fine meanwhile. It takes about 10–25 minutes and shows its steps in the status line, e.g. "testing the local model with the skill …, try 2 of 3 running".
- Results go to the ledger (`"mode": "live"`) and `results/part4/live/esc-NNNN/`. Problems are logged in `results/part4/live/live_worker.log`.
- Closing Slicer also stops the watcher; an unfinished skill check starts over at the next `start`.

**Simulated user.** The `slicer-researcher` agent can play a user in live mode. Start the watcher, open an empty scene, then ask Claude Code, e.g. "Use the slicer-researcher agent for about 5 messages. Persona: radiologist reading a CT."

- It works in your open Slicer, so leave that Slicer and LM Studio alone meanwhile.
- It's real live mode: retries call Opus, and a verified skill is added to the library. For a chat-only test, add "don't press wrong or retry".
- Every step is logged in `results/part4/live/user_sessions/<date>.jsonl`.
- To stop, tell Claude to stop the agent, then press Stop in Slicey if a reply is still running.
