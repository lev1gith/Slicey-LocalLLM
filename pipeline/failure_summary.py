import json
from pathlib import Path
from split import SPLITS_FILE

RESULTS_DIR = Path(__file__).resolve().parent.parent / "results"
INFRA_ERRORS = {"worker_error", "request_error", "code_error"}
SUMMARY_FILE = "failure_summary.json"   # written into the run folder, read by build.py

def main(run_dir):
    records = load_records(run_dir)
    splits = load_splits()
    train = set(splits["train"])
    categories = splits["categories"]
    by_task = group_by_task(records)

    passed, failing, infra = [], [], []
    for task_id in sorted(by_task):
        if task_id not in train:
            continue
        recs = by_task[task_id]

        if any(r["outcome"] in INFRA_ERRORS for r in recs):
            infra.append(task_id)
        elif all(r.get("passed") for r in recs):
            passed.append(task_id)
        else:
            failing.append(task_entry(task_id, recs, categories[task_id], run_dir))

    data = {
        "run_id": run_dir.name,
        "model": records[0]["model"],
        "passed": passed,
        "failing": failing,
        "infra": infra,
    }
    out = write_summary(run_dir, data)
    print_summary(data)
    print(f"-> {out}")

def load_records(run_dir):
    records = []
    result_file = run_dir / "results.jsonl"
    for line in result_file.read_text(encoding="utf-8").splitlines():
        if line.strip():
            record = json.loads(line)
            records.append(record)
    return records

# the whole splits.json: train/val/test ids and each task's category
def load_splits():
    text = SPLITS_FILE.read_text(encoding="utf-8")
    return json.loads(text)

# everything build.py needs about one failing task; chat_log is a full path (or None)
def task_entry(task_id, recs, category, run_dir):
    attempts = []
    for r in recs:
        log = r.get("chat_log")
        attempts.append({
            "repeat": r.get("repeat"),
            "outcome": r["outcome"],
            "passed": r.get("passed"),
            "passed_at_timeout": r.get("passed_at_timeout"),
            "failures": r.get("failures") or r.get("failures_at_timeout") or [],
            "wall_s": r.get("wall_s"),
            "chat_log": str(run_dir / log) if log else None,
        })
    return {
        "task_id": task_id,
        "category": category,
        "attempts": len(recs),
        "passes": sum(1 for r in recs if r.get("passed")),
        "attempts_detail": attempts,
    }

def write_summary(run_dir, data):
    out = run_dir / SUMMARY_FILE
    out.write_text(json.dumps(data, indent=2, ensure_ascii=False), encoding="utf-8")
    return out

# for reading in the terminal; build.py uses the json
def print_summary(data):
    print(f"{data['model']}: passed {len(data['passed'])}, "
          f"failing {len(data['failing'])}, infra errors {len(data['infra'])}")
    for entry in data["failing"]:
        first = entry["attempts_detail"][0]
        reason = first["failures"][0] if first["failures"] else "(no check failure recorded)"
        print(f"  {entry['task_id']} {entry['category']:8} {first['outcome']:9} {reason}")
    if data["infra"]:
        print(f"  infra errors: {', '.join(data['infra'])}")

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
