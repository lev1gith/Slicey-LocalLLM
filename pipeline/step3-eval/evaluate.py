from pathlib import Path
import sys
PIPELINE_DIR = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(PIPELINE_DIR))   # metrics.py lives in pipeline/
from metrics import load_run, run_score, split_infra

# a group is just a collection of model runs with a certain condition, eg group a: used final skills library fully loaded, group b: used initial library

# returns: {model: score} for a group
def load_group(folder):
    group_result = {}
    for result_file in sorted(Path(folder).glob("*/results.jsonl")):
        run_dir = result_file.parent
        records = load_run(run_dir)
        score = run_score(records)
        counted, _ = split_infra(records)
        score["skills"] = {r.get("skills_hash") or r.get("skills_chars") for r in counted}
        model_name = score["model"]
        if model_name in group_result:
            print(f"Warning model: {model_name} already in {folder}, skipping {run_dir.name}")
            continue
        group_result[model_name] = score
    return group_result


# print a warning for anything that makes the group unfair to compare:
# infra errors, missing attempts or tasks, or runs that used different libraries
def check_group(label, scores):
    expected = max((t["attempts"] for s in scores.values() for t in s["tasks"].values()), default=0)
    all_tasks = set().union(*(set(s["tasks"]) for s in scores.values()))
    all_skills = set().union(*(s["skills"] for s in scores.values()))

    for model, score in scores.items():
        if score["infra"] > 0:
            print(f"warning [{label}] {model}: {score['infra']} attempts are infra errors, not counted")
        for task_id, task in score["tasks"].items():
            if task["attempts"] < expected:
                print(f"warning [{label}] {model}: task {task_id} has {task['attempts']}/{expected} attempts")
        missing = all_tasks - set(score["tasks"])
        if missing:
            print(f"warning [{label}] {model}: missing tasks {', '.join(sorted(missing))}")

    if len(all_skills) > 1:
        print(f"warning [{label}]: runs used different libraries: {sorted(all_skills, key=str)}")


def compare(a,b):
    pass
