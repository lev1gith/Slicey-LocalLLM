from metrics import RESULTS_DIR, load_run, run_score
import json
import datetime

PASS_RATE = 2/3  # success rate a task has to reach before gate counts it as passed
# used for the rule that says that tasks that passed before should still pass
# task should pass 2 out of 3 times

# runs gate, decide if the new library should be kept or not, return and save the gate.json file about the decision
def run_gate(old_runs, new_runs, round_no):
    old_run_scores = load_scores(old_runs)
    new_run_scores = load_scores(new_runs)

    result = decide(old_run_scores, new_run_scores)
    result["round"] = round_no
    result["timestamp"] = datetime.datetime.now().isoformat(timespec="seconds")

    print(f"{result['decision'].upper()}, {result['reason']}")
    for model, (old_passes, new_passes) in result["per_model"].items():
        print(f"{model}: {old_passes} --> {new_passes}")

    out_dir = RESULTS_DIR / "part2" / f"round{round_no}"
    out_dir.mkdir(parents=True, exist_ok=True)
    (out_dir / "gate.json").write_text(json.dumps(result, indent=2), encoding="utf-8")
    print(f"Path: {out_dir / 'gate.json'}")

    return result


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

# keep the new library only if the total val passes over all models went up
# and no model lost a task it passed before; otherwise revert
def decide(old, new):
    if set(old) != set(new):
        raise ValueError(f"models differ: only old {sorted(set(old) - set(new))}, "
                         f"only new {sorted(set(new) - set(old))}")
    for model in old:
        old_tasks, new_tasks = set(old[model]["tasks"]), set(new[model]["tasks"])
        if old_tasks != new_tasks:
            raise ValueError(f"{model}: tasks differ (did a run stop early?): "
                             f"only old {sorted(old_tasks - new_tasks)}, "
                             f"only new {sorted(new_tasks - old_tasks)}")

    old_total = sum(score["passes"] for score in old.values())
    new_total = sum(score["passes"] for score in new.values())
    lost = regressions(old, new)

    if lost:
        decision = "revert"
        reason = "regressions: " + "; ".join(f"{m} {', '.join(t)}" for m, t in lost.items())
    elif new_total <= old_total:
        decision = "revert"
        reason = f"score didn't go up ({old_total} -> {new_total})"
    else:
        decision = "keep"
        reason = f"{old_total} -> {new_total} passes, no regressions"

    return {
        "decision": decision,
        "reason": reason,
        "old_total": old_total,
        "new_total": new_total,
        "regressions": lost,
        "per_model": {m: [old[m]["passes"], new[m]["passes"]] for m in sorted(old)},
        "old_runs": {m: old[m]["run_id"] for m in sorted(old)},
        "new_runs": {m: new[m]["run_id"] for m in sorted(new)},
    }

if __name__ == "__main__":

    import argparse
    p = argparse.ArgumentParser(description="Keep or revert a refinement round by comparing validation runs")
    p.add_argument("--old_runs", required=True,
                    help="enter path of the old runs in results/, one per model", nargs="+")
    p.add_argument("--new_runs", required=True,
                    help="enter path of the new runs in results/, one per model", nargs="+")
    p.add_argument("--round", type=int, required=True,
                    help="enter the round number")

    args = p.parse_args()

    run_gate(args.old_runs, args.new_runs, args.round)
