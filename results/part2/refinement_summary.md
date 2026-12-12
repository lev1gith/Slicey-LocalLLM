# Phase 2, Step 2: refinement summary

**Final library:** `skills-final` = library v2 + the hand-written `discover_slicer_api` skill. It has 20 skills, 38,706 characters, all loaded into every prompt. It came out of round 1. Rounds 2–5 were all reverted.

## How the library changed

| version | what | validation passes (3 repeats × 8 tasks per model) |
|---|---|---|
| no skills | Phase 1 baselines (1 repeat, old settings) | 0/8 for every local model; Opus 8/8 |
| v1 (`skills-v1`) | Step 1 build: 19 skills drafted from the training chats, then the generalization rewrite and lint | 23/96 (round 0, 4 models) |
| v2 (`skills-v2`) | round 1: all 19 skills updated from the round 0 training failures | 29/96: **kept** |
| final (`skills-final`) | v2 + `discover_slicer_api` (find unknown API names with filtered `dir()`), written by hand | 29/96 re-measured (4 models); 27/72 for the 3 models used from round 4 on |

Refine only reads **training** chats. Validation tasks contribute only their score to the gate. The gate keeps a round only if the validation total goes up and no task drops by 2 or more passes for any model.

**What the edits were about.** Every round, the frontier model fought the same failure patterns:
- **Invented APIs** (`slicer.util.saveMarkups`, `import slicer.dicomDatabase`, `slicer.modules.ScreenCapture`, …). Answered with "these do NOT exist" lists and the real call in each skill.
- **Reloading on every retry**, which leaves 2–15 copies of a node, and the check expects exactly one. Answered with "load once, guard the loader, verify with a listing". It started as a separate skill (`load_once_and_verify_scene`) and was later folded into the load skill.
- **Broken Python** from small models: one-liners joined with `;`, scripts wrapped in `( … )`, calls cut off at `(`, curly quotes. Answered with `python_call_hygiene`, which was edited in every round.
- **Variables don't survive between calls,** so a NameError, then a reload, then duplicates. Answered with "one script per step".
- **Acting in text instead of in Slicer:** writing text files, or claiming results without running anything. Answered with `act_in_slicer_not_in_text`.

## The rounds

| round | models in the gate | validation before → after | decision | why |
|---|---|---|---|---|
| 1 | qwen, mistral, nemotron, llama | 23 → 29 | **keep** (v2) | +6, no regressions |
| 2 | same | 29 → 20 | revert | nemotron 10 → 3 (lost 02, 04, 31); qwen lost 02 |
| 3 | same | 29 → 27 | revert | nemotron 10 → 6 (lost 31); qwen +3 |
| — | | | | measurement fixes and a rerun of round 1 (below) |
| 4 | qwen, mistral, nemotron, granite | 32 → 30 | revert | granite lost 02 (3 → 1); qwen +2 |
| 5 | qwen, mistral, nemotron | 27 → 25 | revert | total went down; the last round, decided beforehand |

**Measurement fixes after round 3.**
- Claude Code's attribution header made LM Studio reprocess the whole system prompt for every new kind of task prompt, costing 50–90 s of the 150 s limit. That's fixed, and a warm-up request at the start of each run absorbs the cold cache.
- The gate now treats a 1-pass drop as noise.
- Infra errors (Slicer crashes) are no longer counted as model failures.

Round 1's runs were then redone under the new settings, as the baseline for rounds 4 and 5. Re-measured, v2 + `discover_slicer_api` scored 29/96 on validation, the same as before, and 125/288 on training (previously 129).

**Model changes.**
- **Llama 3.2 3B was dropped from refinement** after the rerun: 0/72 on training, mostly looping until the timeout, which gave refine nothing to learn from.
- **Gemma 3 4B** couldn't call tools in LM Studio.
- **Granite 4.0 Micro** replaced llama for round 4 (5/24 validation, 7/72 training). It mostly fails by claiming success after a broken script. Its single regression on the simplest task reverted round 4.
- **Round 5 used 3 models,** with granite and llama kept as data points.

**Why later rounds didn't stick.** Each round rewrites most skills from the same kind of evidence. A rewrite fixes one model's habit and breaks another's: nemotron in rounds 2–3, granite in round 4. Meanwhile, the validation split effectively measures only 4 tasks (below), so real gains of 1–2 passes can't be told apart from noise.

## Final result: what passes and what doesn't

Validation passes out of 3, final library, round 1 rerun:

| task | category | qwen | mistral | nemotron | granite | llama | why |
|---|---|---|---|---|---|---|---|
| 02 load NIfTI | load | 3 | 3 | 3 | 3 | 1 | covered, simple |
| 04 load segmentation | load | 3 | 3 | 2 | 2 | 0 | covered |
| 22 curve markup | measure | 3 | 3 | 3 | 0 | 0 | covered (`create_markups_nodes`) |
| 31 segmentation in 3D | view | 1 | 0 | 0 | 0 | 0 | covered (closed surface, from training task 18), but models load the file several times and time out |
| 14 remove small islands | segment | 0 | 0 | 0 | 0 | 0 | partly covered by the island/mask skills. Qwen solved it 2/3 in round 4 |
| 16 grow a segment | segment | 0 | 0 | 0 | 0 | 0 | **no skill:** the Segment Editor margin effect never comes up in training |
| 26 four-up layout | view | 0 | 0 | 0 | 0 | 1 | **no skill:** models guess layout constants (`slicer.SlicerLayout.FourUpView`, …) |
| 35 save scene as MRML | export | 0 | 0 | 0 | 0 | 0 | **no skill:** only `.mrb` is covered. Models save `Scene.mrml` but leave the data files outside it |

Opus without skills passes all 8, so every task can be done.

**Training** (24 tasks): qwen 51/72, mistral 46, nemotron 28, granite 7, llama 0.
- **Solid:** the load, markup and display tasks, and saving an MRB.
- **Weak:**
  - 25 (segment volume): 0 for every model;
  - 15 (smooth), 13 (largest island), 38 (STL export): at most 1–2 passes.
- **15 is also hard for Opus,** which fails it: its smoothing changed the segment.

**Why tasks fail, in short:**
1. **No skill covers the request** (16, 26, 35). Refinement can't fix this, because it only learns from training tasks, and none of them need these techniques. That's what Step 4 is for.
2. **The model is too weak or too slow,** although a skill exists (31, the segment tasks, and most of granite and llama). Typical signs are reloading, broken syntax, timeouts, and claiming success without checking.
3. **Noise:** with 3 repeats, a task moves by ±1 pass between runs of the same library.

## What carries over to Steps 3 and 4

- **Step 3** evaluates the frozen `skills-final` on the test split, against no skills and v1, with more models and confidence intervals.
- **Validation is effectively spent.** 16, 26 and 35 are never solved and 31 hardly ever, so the gate could only see tasks 02, 04, 14 and 22. A future refinement would need more validation tasks, or more repeats.
- **Step 4** targets exactly the "no skill covers it" failures. Its detector, calibrated on these runs, detects failures well (91% recall, 98% precision), but can't tell a missing skill from a weak model within one attempt.
