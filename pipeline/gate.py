from metrics import RESULTS_DIR, load_run, run_score
import json
import datetime

PASS_RATE = 2/3  # success rate a task has to reach before gate counts it as passed
# used for the rule that says that tasks that passed before should still pass
# task should pass 2 out of 3 times


# score each run with metrics.run_score; returns {model: score}
# (one run per model, so old and new runs can be paired by model)
def load_scores(run_ids):
    scores = {}
    for run_id in run_ids:
        score = run_score(load_run(RESULTS_DIR / run_id))
        if score["model"] in scores:
            raise ValueError(f"two runs for model {score['model']}: "
                             f"{scores[score['model']]['run_id']} and {score['run_id']}")
        scores[score['model']] = score

    return scores


# task ids the run counts as passed
def passed_tasks(score):
    tasks_passed_treshold = set()
    for task_id, task_score in score["tasks"].items():
        if task_score["rate"] >= PASS_RATE:
            tasks_passed_treshold.add(task_id)
    return tasks_passed_treshold


# per model, the tasks that passed in the old run but not in the new one
def regressions(old, new):
    regressed_runs = {}
    for model in old:
        difference = passed_tasks(old[model]) - passed_tasks(new[model])
        if len(difference) != 0:
            regressed_runs[model] = sorted(difference)
    return regressed_runs
