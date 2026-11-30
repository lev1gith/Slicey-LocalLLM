from failure_summary import load_records, group_by_task, INFRA_ERRORS, RESULTS_DIR

def load_run(path):
    return load_records(path)

# split results into 2 lists, 1 where the run encountered an infra error
# and one where it didn't
def split_infra(records):
    non_infra_err_record = []
    infra_err_rec = []
    for record in records:
        if (record["outcome"] in INFRA_ERRORS):
            infra_err_rec.append(record)
            continue
        non_infra_err_record.append(record)
    return non_infra_err_record, infra_err_rec

# return scores for each task, passes, attempts, pass rate
def task_scores(records):
    grouped_records = group_by_task(records)

    scores = {}
    for task_id, task_records in sorted(grouped_records.items()):
        passes = sum(1 for r in task_records if r.get("passed"))
        attempts = len(task_records)
        scores[task_id] = {
            "passes": passes,
            "attempts": attempts,
            "rate": passes / attempts,
        }
    return scores

# takes records and returns one pass rate per repeat
def repeat_scores(records):
    groups = {}
    for r in records:
        groups.setdefault(r.get("repeat", 1), []).append(r)

    rates = {}
    for repeat, repeat_records in sorted(groups.items()):
        passes = sum(1 for r in repeat_records if r.get("passed"))
        rates[repeat] = passes / len(repeat_records)
    return rates

# turn the entire run into 1 summary dict
# called by gate on the old_library, validation run and new library validation
# run, then compares the 2 dicts(results)
def run_score(records):
    counted_records, infra_records = split_infra(records)
    scores_by_task = task_scores(counted_records)
    scores_by_repeat = repeat_scores(counted_records)

    passes = sum(score["passes"] for score in scores_by_task.values())
    attempts = sum(score["attempts"] for score in scores_by_task.values())
    repeat_rates = list(scores_by_repeat.values())

    return {
        "run_id": records[0].get("run_id"),
        "model": records[0].get("model"),
        "passes": passes,
        "attempts": attempts,
        "rate": passes / attempts if attempts else 0.0,
        "repeat_min": min(repeat_rates) if repeat_rates else 0.0,
        "repeat_max": max(repeat_rates) if repeat_rates else 0.0,
        "infra": len(infra_records),
        "tasks": scores_by_task,
    }

def print_score(score):
    header = f"{score['model']}, {score['run_id']}"
    print(header)
    for task_id, task in score["tasks"].items():
        print(f"  {task_id:4} {task['passes']}/{task['attempts']}")
    print(f"total {score['passes']}/{score['attempts']} ({score['rate']:.0%})  "
          f"repeats {score['repeat_min']:.0%}–{score['repeat_max']:.0%}  "
          f"infra {score['infra']}")


if __name__ == "__main__":

    import argparse
    p = argparse.ArgumentParser(description="Pass rates per task and per repeat for one benchmark run")
    p.add_argument("--run_id", required=True,
                    help="run folder name in results/, e.g. qwen3-5-4b_2026-11-26T23-28-28")

    args = p.parse_args()
    path = RESULTS_DIR / args.run_id

    if not (path / "results.jsonl").exists():
        p.error(f"no results.jsonl in {path}")

    print_score(run_score(load_run(path)))
