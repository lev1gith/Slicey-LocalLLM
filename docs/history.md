# Project history

Why things are set up the way they are, and what was learned along the way. For how things work now, see the README in each folder.

## Setup choices

### Why LM Studio

[LM Studio](https://lmstudio.ai/) serves the local models. It was chosen because:

- it gave the best performance of the local servers tried on this machine;
- it runs natively on Apple Silicon;
- it provides a local API server that Slicey connects to;
- it makes it easy to load models and see which model is serving requests.

Alternatives considered:

- **Docker Model Runner** uses `llama.cpp` with Metal on Apple Silicon. It's useful for container-based, repeatable setups.
- **vLLM** is the usual choice on Linux with an NVIDIA GPU. Its Apple Silicon support is experimental, so it isn't used here.

### Which models

- 8B and 12B models were too resource-intensive for this machine, and 2B models couldn't do even the most basic tasks. That leaves the 3–4B range.
- Llama 3.2 3B was trained partly on the outputs of Llama 3.1 8B and 70B (distillation). It's included as a small model that learned from a much larger one, and it adds a fourth model family (Mistral, NVIDIA, Qwen, Meta).
- Llama turned out to be too weak to use: on the round 1 rerun it passed 0/72 train attempts, mostly looping until the timeout, which gives refinement nothing to learn from. From round 4, IBM's Granite 4.0 Micro takes its place in refinement (Gemma 3 4B was tried first, but in LM Studio it doesn't call tools, it only writes code in its reply). Llama's runs stay in `results/`.

### Why one parallel slot

The benchmark runs one task at a time, so extra slots only cost time. LM Studio keeps a separate prompt cache per slot.
- With 4 slots, a request that lands on an unused slot has to process the whole prompt again. With the skills library in the prompt (about 11k tokens) that took 64 s, almost half a task's 150 s limit.
- A timed-out task can also keep generating on one slot while the next task starts on another, which slows both.
- With 1 slot, the prompt is processed once per run and every task reuses it.

## Round 1 rerun

After round 3, two measurement problems were fixed:
- Claude Code's attribution header made LM Studio reprocess the whole system prompt the first time each kind of task prompt appeared (50–90 s of the 150 s limit).
- The first task of each run paid the same cost on a cold cache. Each run now starts with a warm-up request.

A hand-written skill, `discover_slicer_api`, was also added. It's the only skill not written by the pipeline. It teaches finding an API with one filtered `dir()` call instead of guessing names. Its sources are the training tasks with the most "has no attribute" errors (18, 25, 38). Its examples avoid layout and effect names, so they can't give away validation tasks 14, 16 and 26.

Round 4 is the first round under the new setup, so round 1's runs were redone with library v2 + `discover_slicer_api`:
- The new runs are in `round1/train_runs/` and `round1/validation_runs/`; the originals are in `round1/*_old_settings/`.
- `round1/build/` and `round1/gate.json` are from the original round 1, so the totals in `gate.json` refer to the old runs.
- Round 4's gate scores the new runs itself: it runs `run_gate` on the run folders and doesn't read the old `gate.json`.

## Step 4

### Checking the judge against the checks

Before Step 4 relied on it, the judge graded 80 saved scenes from Steps 2 and 3 that have a check result (finished attempts of tasks that write no files):
- 40 from odd task ids, used to tune `judge.md` and the scene text;
- 40 from even task ids, graded once at the end.

It agreed with the check on 40/40 and 40/40, with no false passes. Tuning found one gap: the scene text didn't say which representations a segmentation has (e.g. a closed surface). That was fixed before the final set.

Limit: the failed scenes were clear failures (empty scenes, duplicates, wrong names, types or layouts). None was only slightly off, e.g. grown by 3 mm instead of 2.

### First escalations

**First escalation** (`results/part4/esc-0001/`, task 51, qwen): the first attempt timed out and the 3 before runs failed (0/3). Opus solved it in 5 s. The new skill `switch_view_layout` passed 3/3 after runs (17–21 s each), so it was added to the library.

**Up to 26 December 2026** (`results/part4/escalations.jsonl`, qwen):
- **11 escalations ended with an accepted skill,** new or updated: 8 in benchmark mode (tasks 51, 54–57 and 61–63) and 3 in live mode (`esc-0018`, `esc-0021`, `esc-0023`).
- **2 were not verified** (tasks 52 and 53, below) and **2 ended as `infra`** (both task 64, before the judge saw the input files).
- **`ok` in the ledger doesn't mean the answer was right,** only that the detector saw no failure. The first attempts at tasks 53, 59 and 64 were quick wrong answers that it let through.

The **first live escalation** (`esc-0018`, a color legend shown only in the Red view) went from 0/3 before runs to 3/3 with the new skill `show_color_legend_in_views`. The same request then passed on the first try.

**Look-alike tasks that ended as not verified.** Two of the new tasks are look-alikes of validation tasks, and their escalations did not produce an accepted skill, so those validation tasks stay uncovered by Step 4:
- **Task 52** (shrink a segment by 2 mm, like validation task 16; `esc-0002`): 0/3 before, then 0/3 and 1/3 with the two versions of the skill. 4 of the 6 attempts ran out of time (150 s), and one gave the segmentation the wrong name.
- **Task 53** (save a scene as `.mrml` with its data files, like validation task 35; live `esc-0020`): 0/3 before, then 1/3 and 1/3. Two attempts saved everything but named the scene file wrong, one loaded the data twice, and one ran out of time.

So a skill can fix the core mistake while a 4B model still slips on details or time. Such skills are left out on purpose: a skill is only kept if the model passes 2 of 3 attempts with it.

### Calibrating the detector on the Step 2 runs

The detector's rules are chosen on runs that already exist, because they're the only attempts where the right answer is known. There are 1,533 attempts with chat logs and check results from 5 models.
- Validation tasks 16, 26 and 35 are known missing-skill failures: no skill covers them, and Opus solves them.
- The other failures happened with a skill available, so they show model weakness.

This lets a rule be tested before any frontier call is paid for, without Slicer or LM Studio. The limit is that the missing-skill label rests on only 3 tasks.

First result:
- The signals separate passed from failed attempts clearly (1 call and no errors, vs 3–4 calls, errors and mostly a timeout).
- Matching the request against the skills (BM25) doesn't tell a missing skill apart either, because uncovered requests share their words with nearby skills.
- Within one model, a failure on an uncovered task looks the same as one on a covered task, so no rule on a single attempt can tell a missing skill from model weakness.
- Between models, weakness is clear. Pass rates on covered tasks are qwen 71%, mistral 60%, nemotron 39%, granite 14% and llama 2%. Llama also has syntax errors in about 80% of its failures, against about 10% for the others.

So weakness is judged per model, not per attempt, and whether a skill was really missing is shown by verification: if the local model passes with the new skill, it was.
