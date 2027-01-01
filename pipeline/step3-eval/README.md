# Step 3: Evaluation

Measures how much the frozen library helps each local model, on test tasks that had no influence on the skills. The results are in [`results/part3/report/report.md`](../../results/part3/report/report.md).

## Files

| File | What it does |
|---|---|
| `evaluate.py` | Scores finished runs and compares conditions, e.g. with and without skills |
| [`../metrics.py`](../README.md#metricspy) | The scores it uses, shared with Step 2 |

## Setup of the evaluation

- **The library is frozen** as the git tag `skills-final` (library v2 + `discover_slicer_api`; see [`results/part2/refinement_summary.md`](../../results/part2/refinement_summary.md)). From here on, nothing changes it.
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

## Running it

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

## File details

### `evaluate.py`

*Diagram box: Compare against no skills*

It never starts a run, so it can score any benchmark. A comparison `A:B` shows, per model:
- **Δ passes**: A's passes minus B's;
- **wins and losses**: the tasks where A passed more often than B (wins) or less often (losses), with the pass counts;
- the differences in median time and timeout rate.

Pass rates and Δ come with a **95% bootstrap interval**. The tasks are resampled, not the attempts, because the repeats of one task are not independent and resampling attempts would make the interval too narrow. `P(Δ≤0)` is the share of resamples in which A was not better than B. With 16 test tasks the intervals are wide; read them before trusting a small Δ.

**Infra errors** (worker, request or code errors, not model failures) are not counted as attempts. The report lists them per run and warns about them, about tasks with missing attempts, and about groups whose runs used different libraries.
