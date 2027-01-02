# Pipeline

Builds, refines and evaluates the skills library. Steps 1 and 2 and the shared files are in this folder; the later steps have their own: [Step 3](step3-eval/README.md) (evaluation) and [Step 4](step4-autoskill/README.md) (unknown tasks). The skills themselves are in [`skills/`](../skills/README.md).

The baselines show what local models get wrong. The pipeline tries to fix that with a **skills library**: short, reusable instructions written by the frontier model and given to the local models. A skill is a recipe for using Slicer, for example "save a node with `slicer.util.saveNode(node, path)` and check the return value". It isn't the answer to a specific task.

The goal is a library that lets local models solve most tasks on their own. When they meet something new, they call the frontier model once, and the answer becomes a new skill. The main risk is **overfitting**: skills that only work on the benchmark tasks they were written from. Most of the design below exists to prevent and detect that.

![Skills library pipeline](../docs/images/skills_library.png)

## Files

| File | Used in | What it does |
|---|---|---|
| `split.py` | Step 1 | Makes the fixed training/validation/test split |
| `failure_summary.py` | Steps 1, 2 | Lists a run's failed training tasks, as input for the frontier model |
| `build.py` | Step 1 | Writes the first library: draft, generalization rewrite, lint |
| `refine.py` | Step 2 | Edits the skills based on the training failures (no benchmark runs, no git) |
| `refine_round.py` | Step 2 | Runs one whole round: refine, validation runs, gate, training runs. An interrupted round continues where it stopped |
| `gate.py` | Step 2 | Compares two sets of validation runs and decides: keep the edits or revert |
| `lint.py` | Steps 1, 2, 4 | Rejects skills that contain details of the benchmark tasks |
| `library.py` | all | Loads, saves and renders the skills |
| `retrieve.py` | skills modes | Picks which skills go into the prompt |
| `llm.py` | Steps 1, 2, 4 | The only place that calls the frontier model |
| `metrics.py` | Steps 2, 3, 4 | Loads results and calculates the scores, e.g. those `gate.py` and `evaluate.py` compare |

More on most of them under [File details](#file-details).

## Step 1: Initial library build

- **Split the tasks:**
  - training 60%, validation 20%, test 20%;
  - split by task id, so every run of a task stays in the same set;
  - stratify, so each set contains every category (load, segment, export, …).

  The split is fixed once and never redrawn. Redrawing would let every task gradually shape the library.
- **Evaluate the training chats.** The frontier model reads the local models' failed chats next to Opus's successful ones for the same tasks. It sees where the local models went wrong (made-up APIs, path typos, faked outputs) and how the task should be done. It doesn't see the check code.
- **Draft skills** from those findings.
- **Generalization rewrite.** The frontier model rewrites each draft so it describes the general technique, not the task it came from. For example, "threshold Bone 300–800 in Benchmark CT" becomes "create a segment from a threshold range with …".
- **Leakage lint.** An automatic check that rejects any skill containing a fixture file name, node or segment name, or numeric value from the task prompts. The extended tasks (67–396) don't count: they're in no split, and names like `a` in their prompts would reject every skill. An update isn't blamed for problems the skill already had. It catches what the rewrite missed, and it runs after the rewrite because the rewrite could reintroduce such details. A rejected skill goes back to drafting.
- The skills that pass make up **library v1**.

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

`<local runs...>` are the run folder names of the local models, separated by spaces. Each category takes two Claude calls (draft and rewrite), plus two more for the second round, and each call sees the skills already in the library, so it doesn't write them again.

**Why `load` first:** almost every task starts by loading data, and in the baselines most tasks failed at that step. If another category ran first, it would write its own loading skill under a different name. Lint only rejects a duplicate with the same file name, so the library would end up with several overlapping loading skills. Running `load` first means the loading skills come from the loading evidence, and every later category sees them.

**4. Check the result.** Skills that still failed lint are in `rejected/` in the build folder (see below). `uv run python pipeline/lint.py` lints the whole library and exits with 1 if a skill fails. Review the new files in `skills/library/`, then commit and tag the library as `skills-v1`.

### Build output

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

## Step 2: Refinement

Each round edits the skills once, then tests whether the edits help:

- **Only training chats are read.** The frontier model sees the chats of failed training tasks. Validation tasks contribute their scores, never their chats, so the validation score stays an honest measure of generalization.
- **The gate decides.** A round is kept only if the total validation passes go up and no task drops by more than one pass for any model (e.g. from 3 of 3 to 1 of 3). With 3 repeats, a drop of one pass is treated as noise. The round's edits are judged together, because skills affect each other.
- **Each kept round is a new library version,** tagged in git as `skills-v2`, `skills-v3`, …. Stop when the validation score stops improving.

```mermaid
flowchart TD
    A["Base round's training runs<br/>with failure summaries"] --> B["refine.py: Claude edits skills<br/>from the training failures"]
    B --> C["Rewrite and lint<br/>up to 2 rounds"]
    C --> D["Validation runs<br/>with the edited library"]
    D --> E{"gate.py"}
    E -->|"total up and no task<br/>dropped by more than 1 pass"| F["Keep: training runs<br/>with the new library"]
    E -->|"otherwise"| G["Revert the library"]
    F --> H["Commit and tag skills-vN"]
    H --> I["Next round starts from this round"]
    G --> J["Next round starts from<br/>the last kept round"]
```

### Running a round

`refine_round.py` runs the whole round shown above. It needs Slicer and LM Studio running, like a benchmark, and the base round's training and validation runs must already exist in `results/part2/`.

```bash
uv run python pipeline/refine_round.py --round 2
```

- `--round N` (required, 1 or more): everything goes to `results/part2/roundN/`. Round 0 is the `skills-v1` library.
- `--models`: the models whose runs are used for the evidence, validation, gate and training runs. Default: `qwen3-5-4b`, `nvidia/nemotron-3-nano-4b` and `mistralai/ministral-3-3b`. Use the same set every round.
- `--reference_run`: the frontier run whose passed chats are shown as examples. Default: the Step 1 Opus run.

**It never runs git.** At the end it prints the commands to commit and tag the new version, or to throw the edits away. Run them before the next round: `refine.py` refuses to start with uncommitted changes in `skills/library/`.

**It resumes.** Run the same command again after a crash or Ctrl+C. It skips `refine.py` if `build/changes.json` exists, keeps every complete run, reruns only the incomplete or missing ones, and skips the gate if `gate.json` exists. A run counts as complete if it has every task of the split 3 times without infra errors.

### Refinement output

Each round has its own folder. It's one per round, not per library version, because a rejected round still has runs to keep:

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

The results of each round are in [`results/part2/refinement_summary.md`](../results/part2/refinement_summary.md), and the round 1 rerun is explained in [`docs/history.md`](../docs/history.md#round-1-rerun).

## Skills modes

The whole library is long for small models: about 39,000 characters in `skills-final`, 57,500 in `skills-s4-01`, which includes Step 4's skills, and about 372,000 in `skills-adv` with its 129 skills. `--skills_mode` chooses how the skills reach the model (`pipeline/retrieve.py`, called by the worker):

| Mode | What goes into the prompt |
|---|---|
| `full` (default) | the whole library; Steps 1–3 use this. `skills-adv`, and so the current `skills/library/`, is too long for it |
| `bm25` | the skills that best match the task prompt, whole. BM25 is a ranking by shared words. Limited to `--skills_budget` characters. The test-file path is replaced by `{TEST_FILES}` before matching, so the path's words don't count |
| `index` | only an index: each skill's name and description. The skills folder is shared read-only, and the model opens the skills it needs with `read_text_file` |
| `hybrid` | `bm25`'s skills whole, plus an index of the 12 next best matches (the whole rest, if the library has no more than that). A skill that's already in the prompt isn't listed again in the index. The index tells the model to follow the skills it was given first and to open another one only for a step they don't cover |

The modes are still being compared on the validation tasks. Live mode has its own mode and budget settings, see [Step 4](step4-autoskill/README.md#how-skills-reach-the-model).

**How a skill gets picked** (`bm25`, and the whole-skill part of `hybrid`):
- The **default skills** always go in first, in every mode: the skills with `always: true` in their header, or in a library where no skill has that line, `python_call_hygiene`, `act_in_slicer_not_in_text` and `discover_slicer_api`. Their words rarely match a request, so BM25 would almost never pick them, yet most tasks need them. They count against the budget.
- The other skills are scored with BM25 against the task prompt. Each skill is matched on its name, its description (counted three times, so the description weighs more than the body) and its body.
- Only the 3 best matches are candidates. They are taken best first while they fit in the budget; one that's too big is skipped. Filling the rest of the budget with small skills from further down gave the model recipes for other tasks, which it mixed into its script.

To see which skills each task would get, without Slicer or a model: `uv run python pipeline/retrieve.py --split val --budgets 12000`.

`skills-adv` was used in `hybrid` mode with a budget of 12,000 characters; the results are in [`results/local_models_summary.md`](../results/local_models_summary.md).

## Exporting a library for Slicey

Slicey can install skills itself from a URL or a folder (Settings, Skills). It expects the Agent Skills layout, one folder per skill with a `SKILL.md` file, and picks the skills for each message the way `hybrid` mode does. `export_skills.py` converts a library to that layout and zips it:

```
uv run python pipeline/export_skills.py skills/library_version/skills-adv build/slicey-skills
```

This writes `build/slicey-skills/<skill-name>/SKILL.md` and `build/slicey-skills.zip`. Skill names get hyphens instead of underscores (also where one skill names another), `always: true` is kept, and `sources` is left out. The zip can be put anywhere Slicey can download it from, e.g. as a release asset.

## File details

### `split.py`

*Diagram box: Setup*

Makes the stratified 60/20/20 split by task id and category, and writes `splits.json`.

### `failure_summary.py`

*Diagram box: Training chats*

Summarises one run's failures. It reads `results.jsonl`, keeps **only training tasks** (from `splits.json`), and lists the ones that didn't pass every repeat, with their outcome, check failures and chat log path. Harness errors are listed separately, since they aren't model failures. Writes `failure_summary.json` into the run folder and calls no model.

### `build.py`

*Diagram box: Evaluate the training chats, Frontier model drafts skills, Generalization rewrite*

Reads the `failure_summary.json` of the local models' runs and of a reference run (Opus), groups the failed training tasks by category, and runs this loop for each category:

```mermaid
flowchart TD
    A["Draft: Claude writes skills<br/>from the category's evidence"] --> B["Generalization rewrite"]
    B --> C{"Lint"}
    C -->|"pass"| D["Saved to skills/library"]
    C -->|"fail, round 1"| E["Redraft only the failed skills<br/>with lint's problems"]
    E --> B
    C -->|"fail, round 2"| F["Rejected: build folder, rejected/"]
```

- **The draft** gets the task prompts, the trimmed failed chats, the reference model's passing chats and the current library.
- **The rewrite** gets only the drafted skills, not the evidence, so it can't copy anything from it.
- **Only training tasks go in,** so validation or test chats can't reach the frontier model by accident.

### `lint.py`

*Diagram box: Leakage lint*

Every problem it reports says which string matched. A skill is rejected if it has any of these:
- no `sources`, or a source that isn't a training task or an escalation id (`esc-0003`);
- a task id (`task 34`, `check_05`, `esc-0003`);
- the name of a file or folder in `checks/test_files`, or an absolute path (`/Users/…`, `/home/…`);
- 6 or more consecutive words copied from any task prompt (at least 3 of them real words, so runs of numbers don't count);
- a node or segment name that a prompt puts in backticks;
- a number from the prompts (integers up to 10 are never flagged).

It compares against the prompts of **all** tasks, not just training ones. Generic Slicer words (`Sagittal`, `Bone`, …) are allowed.

### `library.py`

*Diagram box: Skills library V1*

Loads and saves skill files, and renders the library into the text that goes into the system prompt. Small models degrade with long prompts, so the worker records the length of that text with every result.

### `llm.py`

*Diagram box: every "frontier model" box*

`ask(prompt)` returns Claude's reply as text.
- **Runs on the Claude subscription,** through `claude -p` (Claude Code without the interactive session). `ANTHROPIC_API_KEY` is removed from its environment, so a key in your shell is never billed. Switching to the API would only change this file.
- **Claude sees only the prompt.** It runs with no tools, MCP servers or user settings, in an empty temporary folder, so it can't read the checks or the validation and test prompts.
- **Models are named by full id** (`claude-opus-5-5`; the judge uses `claude-sonnet-5-5`), so results don't change when an alias moves to a newer model.
- **`find_claude()`** looks on `PATH`, in the usual install folders and in the Agent SDK, so it also works from a Slicer started from the Dock.

### `refine.py`

*Diagram box: Setup a and b, Frontier model edits the skills, Generalization rewrite*

The editing part of a round; `refine_round.py` does the rest.
- For each category with failed training tasks, Claude returns a list of changes: **update** or **remove** an existing skill, or **add** a new one.
- Updates and adds go through the same rewrite and lint loop as in `build.py`. Removes are carried out at the end.
- Everything goes to `results/part2/round<N>/build/`. Its `changes.json` says what each change was, why, and whether it was saved, rejected or removed.
- It can also run on its own, with `--run_ids`, `--reference_run`, `--round` and `--categories`.

### `refine_round.py`

*Diagram box: the whole loop, Version each round*

See [Running a round](#running-a-round). It starts the benchmark runs itself (`run_benchmark.py --skills skills/library --repeats 3`) and moves each new run folder from `results/` into the round's folder.

### `gate.py`

*Diagram box: Keep this round's edits … otherwise revert*

Applies the rule from [Step 2](#step-2-refinement) to the old and new validation runs, one run per model, and writes `gate.json` with the decision and the tasks that got worse. The allowed drop is `MAX_DROP`. It can also be run on its own with `--old_runs`, `--new_runs` and `--round`. It refuses to compare runs that don't have the same models and tasks, for example when a run stopped early.

### `metrics.py`

*Diagram box: the validation score the gate compares*

Loads a run's results, sets infra errors (worker, request or code errors) aside, and counts passes per task, per repeat and in total, with the average and spread over the repeats.
