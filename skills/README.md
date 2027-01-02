# Skills

The skills library and what belongs to it. How the skills are made is in [`pipeline/`](../pipeline/README.md).

**Don't put a README or any other `.md` file in `library/` or in a `library_version/` folder:** every `.md` file there is loaded as a skill.

## Files

| Path | What it is |
|---|---|
| `library/` | The current skills, one `.md` per skill, e.g. `load_data_file_with_slicer_util.md` |
| `library_version/` | Frozen copies of tagged libraries (`skills-v1`, `skills-final`, `skills-s4-01`) and the hand-restructured libraries `skills-work` and `skills-adv`, used for benchmarks |
| `splits.json` | Which tasks are for training, validation and test |
| `prompts/` | The instructions for the frontier model (below) |
| `external/` | Someone else's Slicer skill, benchmarked for comparison |

### Prompts

| File | Used by | What it turns into what |
|---|---|---|
| `draft_skills.md` | `build.py` | evidence → draft skills |
| `refine_skills.md` | `refine.py` | training failures → skill edits |
| `escalate_skill.md` | Step 4 (`escalate.py`) | failed local chat + frontier chat → one skill |
| `judge.md` | Step 4 (`judge.py`) | request + scene text → pass, fail or can't tell |
| `generalization_rewrite.md` | `build.py`, `refine.py`, Step 4 | draft skills → general skills |

## Details

### `library/`

The skills, one Markdown file each, named after the skill. A short header gives a one-line `description`, the `category` and the training tasks it came from (`sources`); the body is the recipe itself. For example, the start of `discover_slicer_api.md`:

```
---
description: Use when you are not sure a Slicer function, method, constant or module name exists, instead of guessing or retrying a failed name
category: load
sources: 18, 25, 38
---
Don't guess a name twice. Look it up with **one** short filtered call, then use a name exactly as printed.
```

A skill that must be in every prompt has one more header line, `always: true` (see [Skills modes](../pipeline/README.md#skills-modes)).

Skills written in Step 4 list an escalation id (`esc-0018`) as source instead of a task id. The library is versioned with git tags, so any result can be traced back to the exact library it ran with:
- `skills-v1`: Step 1's library;
- `skills-v2`: round 1 kept;
- `skills-final`: v2 plus `discover_slicer_api`, frozen for Step 3;
- `skills-s4-01`: after Step 4's first accepted skills.

### `library_version/`

Copies of tagged libraries, exported with `git archive <tag> skills/library | tar -x -C skills/library_version/<tag> --strip-components=2`. Benchmarks point `--skills` here, so `skills/library/` can keep changing. Never edit them: `skills_hash` would no longer match the tag.

Two libraries here are not tagged copies of `library/`. They were restructured by hand for Qwen 3.5 4B and the extended task set:
- `skills-work`: the skills regrouped into fewer, complete recipes, with the always-needed rules marked `always: true`;
- `skills-adv`: 129 skills for tasks 01–48 and 67–396, made for `hybrid` mode. Its `core_rules` skill describes how Slicey runs scripts for local models (variables kept between scripts, API pre-check, stepwise execution). Results: [`results/local_models_summary.md`](../results/local_models_summary.md). To use it in Slicey outside the benchmark, see [Exporting a library for Slicey](../pipeline/README.md#exporting-a-library-for-slicey).

### `splits.json`

Which task ids are in training, validation and test. Written once by `split.py`; the prompts are in [`tasks/task_prompts.md`](../tasks/task_prompts.md).
- Tasks 01–40: training, validation and test, stratified split by task id and category. Training and validation never changed.
- Tasks 41–48: added to the test split on 2026-12-13, before any test run (the `extended` field).
- Tasks 49–50: realistic requests without checks, kept for Step 4. In no split.
- Tasks 51–66: Step 4's new tasks, in no split. 51–57 add new techniques; 58–66 are look-alikes of validation and test tasks that no skill covers (same technique, different details), so those splits stay held out. Step 4 never runs the validation or test prompts themselves.

- Tasks 67–396: the extended task set, with checks, in no split. They were used to develop `skills-adv`, so results on them are not held-out results.

A new task goes at the end of `tasks/task_prompts.md` with the next free number and stays out of `splits.json`.

### `prompts/`

The instructions given to the frontier model, with placeholders the pipeline fills in. Keeping them as files means they're versioned and can be reviewed like the skills.
