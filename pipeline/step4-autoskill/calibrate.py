# Step 4 computes the detector's signals for every attempt in the given run folders and
# compares them by outcome, task and model, to choose the detector's thresholds
import json
import re
import statistics
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent.parent))   # pipeline/, for metrics and failure_summary
from metrics import load_run, split_infra
from failure_summary import load_splits
from signals import chat_signals

LABELS = ("ok", "suspect", "escalate")
MEDIAN_SIGNALS = ("n_calls", "n_errors", "max_error_streak", "n_lookups", "wall_s")
ERROR_KINDS = ("unknown_api", "syntax", "file", "other")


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


# medians of the signals over a group of rows (medians, so a few runaway attempts don't pull them up),
# plus the timeout and final-ok shares
def summarize(rows):
    def median(values):
        values = [v for v in values if v is not None]
        return statistics.median(values) if values else None

    summary: dict = {"n": len(rows)}
    for key in MEDIAN_SIGNALS:
        summary[key] = median(r[key] for r in rows)
    for kind in ERROR_KINDS:
        summary[kind] = median(r["errors_by_kind"][kind] for r in rows)
    summary["timeout_rate"] = sum(r["timed_out"] for r in rows) / len(rows) if rows else 0.0
    summary["final_ok_rate"] = sum(r["final_ok"] is True for r in rows) / len(rows) if rows else 0.0
    return summary


# rows grouped by a key, each group summarized: {group: summary}
def summarize_by(rows, key):
    groups = {}
    for r in rows:
        groups.setdefault(r[key], []).append(r)
    return {g: summarize(groups[g]) for g in sorted(groups, key=str)}


# one markdown table per summary dict: {group: summary}
def table(title, summaries):
    cols = ["n", *MEDIAN_SIGNALS, *ERROR_KINDS, "timeout_rate", "final_ok_rate"]
    lines = [f"## {title}", "", "| group | " + " | ".join(cols) + " |", "|---" * (len(cols) + 1) + "|"]
    for group, s in summaries.items():
        cells = []
        for c in cols:
            v = s[c]
            if v is None:
                cells.append("–")
            elif c.endswith("_rate"):
                cells.append(f"{v:.0%}")
            else:
                cells.append(f"{round(v, 1):g}")
        lines.append(f"| {group} | " + " | ".join(cells) + " |")
    return "\n".join(lines + [""])


# loads and labels the attempts, prints the tables, and with out also saves calibration.md and .json
def main(folders, uncovered, out):
    rows = load_attempts(folders)
    if not rows:
        raise SystemExit(f"no attempts with chat logs found in {', '.join(folders)}")
    for row in rows:
        row["label"] = label(row, uncovered)

    by_label = summarize_by(rows, "label")
    by_label = {l: by_label[l] for l in LABELS if l in by_label}   # ok, suspect, escalate order
    failed_by_model = summarize_by([r for r in rows if r["label"] != "ok"], "model")

    text = "\n".join([
        "# Detector calibration", "",
        f"{len(rows)} attempts from {', '.join(folders)}; uncovered tasks: {', '.join(sorted(uncovered))}.",
        "Medians per group, except the two rates.", "",
        table("Signals per label", by_label),
        table("Failed attempts per model", failed_by_model),
    ])
    print(text)
    if out:
        out = Path(out)
        out.mkdir(parents=True, exist_ok=True)
        (out / "calibration.md").write_text(text + "\n", encoding="utf-8")
        data = {"folders": folders, "uncovered": sorted(uncovered), "by_label": by_label,
                "failed_by_model": failed_by_model, "rows": rows}
        (out / "calibration.json").write_text(json.dumps(data, indent=1) + "\n", encoding="utf-8")
        print(f"written to {out}/calibration.md and calibration.json")
    return rows


if __name__ == "__main__":
    import argparse
    p = argparse.ArgumentParser(description="Compare the detector's signals across labelled attempts")
    p.add_argument("--runs", action="append", required=True,
                   help="folder with runs (repeatable), searched recursively, e.g. results/part2")
    p.add_argument("--uncovered", required=True,
                   help="comma-separated ids of tasks no skill covers, e.g. 16,26,35")
    p.add_argument("--out", help="folder for calibration.md and calibration.json")
    args = p.parse_args()
    main(args.runs, set(args.uncovered.split(",")), args.out)
