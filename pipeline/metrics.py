from pathlib import Path
from failure_summary import load_records, group_by_task, INFRA_ERRORS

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
