# Step 4 computes the detector's signals for every attempt in the given run folders and
# compares them by outcome, task and model, to choose the detector's thresholds
import re
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent.parent))   # pipeline/, for metrics and failure_summary
from metrics import load_run, split_infra
from failure_summary import load_splits
from signals import chat_signals


# one row per attempt below the given folders: its signals plus the labels the detector never sees
# (passed, model, task, split, category, round); infra errors and attempts without a chat log are skipped
def load_attempts(folders):
    splits = load_splits()
    split_of = {t: name for name in ("train", "val", "test") for t in splits[name]}
    rows = []
    for folder in folders:
        for result_file in sorted(Path(folder).rglob("results.jsonl")):
            run_dir = result_file.parent
            counted, _ = split_infra(load_run(run_dir))
            # the round comes from the path (results/part2/round3/...); None outside part2
            round_match = re.search(r"round(\d+)", str(run_dir))
            for r in counted:
                chat_file = run_dir / (r.get("chat_log") or "")
                if not r.get("chat_log") or not chat_file.exists():
                    continue
                signals = chat_signals(chat_file.read_text(encoding="utf-8"), r)
                rows.append({
                    "passed": bool(r.get("passed")),
                    "model": r["model"],
                    "task": r["task_id"],
                    "repeat": r.get("repeat"),
                    "split": split_of.get(r["task_id"]),
                    "category": splits["categories"].get(r["task_id"]),
                    "round": int(round_match.group(1)) if round_match else None,
                    "run_id": run_dir.name,
                    **signals,
                })
    return rows


# the answer the detector should give for one attempt; uncovered = ids of tasks no skill covers.
# Approximate: a failure on a covered task counts as model weakness, though the skill may lack a detail
def label(row, uncovered):
    if row["passed"]:
        return "ok"
    if row["task"] in uncovered:
        return "escalate"
    return "suspect"


if __name__ == "__main__":
    from collections import Counter
    rows = load_attempts(sys.argv[1:] or ["results/part2"])
    uncovered = {"16", "26", "35"}   # temporary until the --uncovered argument
    print(len(rows), "attempts")
    print(Counter(r["model"] for r in rows))
    print(Counter((r["split"], r["passed"]) for r in rows))
    print(Counter(label(r, uncovered) for r in rows))
