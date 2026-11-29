import json
from pathlib import Path
from split import SPLITS_FILE

RESULTS_DIR = Path(__file__).resolve().parent.parent / "results"
INFRA_ERRORS = {"worker_error", "request_error", "code_error"}

def main(run_dir):
    records = load_records(run_dir)
    train = load_splits()
    by_task = group_by_task(records)

    passed, failing, infra = [], [], []
    for task_id in sorted(by_task):
        if task_id not in train:
            continue
        recs = by_task[task_id]

        if any(r["outcome"] in INFRA_ERRORS for r in recs):
            infra.append(task_id)
        elif all(r["passed"] for r in recs):
            passed.append(task_id)
        else:
            failing.append(task_id)
    print(len(passed), len(failing), len(infra))

def load_records(run_dir):
    records = []
    result_file = run_dir / "results.jsonl"
    for line in result_file.read_text(encoding="utf-8").splitlines():
        if line.strip():
            record = json.loads(line)
            records.append(record)
    return records

def load_splits():
    text = SPLITS_FILE.read_text(encoding="utf-8")
    splits = json.loads(text)
    train = set(splits["train"])
    return train

def group_by_task(records):
    groups = {}
    for record in records:
        groups.setdefault(record["task_id"], []).append(record)
    return groups


if __name__ == "__main__":
    import argparse
    p = argparse.ArgumentParser(description="List failing train tasks from benchmark run")
    p.add_argument("--run_id", required=True,
                   help="run folder name in results/, e.g. qwen3-5-4b_2026-11-26T23-28-28")

    args = p.parse_args()
    path = RESULTS_DIR / args.run_id

    if not (path / "results.jsonl").exists():
        p.error(f"no results.jsonl in {path}")

    main(run_dir=path)
