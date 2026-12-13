from pathlib import Path
import sys
import statistics
import json
import random
PIPELINE_DIR = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(PIPELINE_DIR))   # metrics.py lives in pipeline/
N_BOOTSTRAP = 2000 # resamples per interval, more is slower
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
        score["attempts_rows"] = [
            {"task": r["task_id"], "repeat": r.get("repeat"), "passed": bool(r.get("passed")),
             "outcome": r["outcome"], "wall_s": r.get("wall_s"),
             "passed_at_timeout": r.get("passed_at_timeout"),
             "output_tokens": (r.get("session_usage") or {}).get("outputTokens")}
            for r in counted]
        score["time"] = time_stats(score["attempts_rows"])
        score["rate_ci"] = bootstrap_rate(score["tasks"])

        model_name = score["model"]
        if model_name in group_result:
            print(f"Warning model: {model_name} already in {folder}, skipping {run_dir.name}")
            continue
        group_result[model_name] = score
    return group_result


# time and timeout figures for one run, from its attempt rows
def time_stats(rows):
    task_times = [row["wall_s"] for row in rows if row["wall_s"] is not None]
    median_s = statistics.median(task_times) if task_times else None
    mean_s = statistics.mean(task_times) if task_times else None

    timeouts = sum(1 for row in rows if row["outcome"] == "timeout")
    timeout_rate = timeouts / len(rows) if rows else 0.0
    # timed out, but the scene was already correct: the model was solving it, just too slowly
    passed_at_timeout = sum(1 for row in rows if row["passed_at_timeout"])
    return {"median_s": median_s, "mean_s": mean_s,
            "timeout_rate": timeout_rate, "passed_at_timeout": passed_at_timeout}


# resamples tasks, not attempts: a task's repeats are correlated, so resampling attempts would make the interval too narrow
def bootstrap_rate(tasks):
    if not tasks: return None
    rng = random.Random(0)
    ids = list(tasks)
    rates = []

    for _ in range(N_BOOTSTRAP):
        draw = rng.choices(ids, k=len(ids))
        passes = sum(tasks[t]["passes"] for t in draw)
        attempts = sum(tasks[t]["attempts"] for t in draw)
        rates.append(passes / attempts)

    rates.sort()
    return rates[int(0.025 * N_BOOTSTRAP)], rates[int(0.975 * N_BOOTSTRAP) - 1]


# interval for a total delta, resamples (model, task) pairs, each task compared with itself
# also returns how often A wasn't better
def bootstrap_delta(diffs):
    if not diffs: return None
    rng = random.Random(0)
    deltas = []

    for _ in range(N_BOOTSTRAP):
        draw = rng.choices(diffs, k=len(diffs))
        deltas.append(sum(draw))
    p_not_better = sum(1 for d in deltas if d <= 0) / N_BOOTSTRAP
    deltas.sort()
    return deltas[int(0.025 * N_BOOTSTRAP)], deltas[int(0.975 * N_BOOTSTRAP) - 1], p_not_better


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


# a, b are two {model: score} dicts
def compare(a,b):
    result = {"models": {}}
    all_diffs = []
    for model in sorted(a.keys() & b.keys()):
        common_tasks = a[model]["tasks"].keys() & b[model]["tasks"].keys()
        model_passes_a, model_passes_b = 0, 0
        wins, losses = {}, {}
        diffs = []
        for task in sorted(common_tasks):
            task_passes_a = a[model]["tasks"][task]["passes"]
            task_passes_b = b[model]["tasks"][task]["passes"]

            model_passes_a += task_passes_a
            model_passes_b += task_passes_b
            diffs.append(task_passes_a - task_passes_b)

            if task_passes_a > task_passes_b:
                wins[task] = (task_passes_a, task_passes_b)
            elif task_passes_a < task_passes_b:
                losses[task] = (task_passes_a, task_passes_b)
        # time deltas are over the whole runs; negative = a was faster / timed out less
        median_a, median_b = a[model]["time"]["median_s"], b[model]["time"]["median_s"]
        result["models"][model] = {"passes_a": model_passes_a, "passes_b": model_passes_b,
                                   "delta": model_passes_a - model_passes_b,
                                   "wins": wins, "losses": losses,
                                   "median_s_delta": median_a - median_b if median_a is not None and median_b is not None else None,
                                   "timeout_rate_delta": a[model]["time"]["timeout_rate"] - b[model]["time"]["timeout_rate"],
                                   "delta_ci": bootstrap_delta(diffs)}
        all_diffs += diffs   # the total's interval pools every shared model's task pairs

    total_passes_a = sum(m["passes_a"] for m in result["models"].values())
    total_passes_b = sum(m["passes_b"] for m in result["models"].values())
    result["total"] = {"passes_a": total_passes_a, "passes_b": total_passes_b,
                       "delta": total_passes_a - total_passes_b,
                       "delta_ci": bootstrap_delta(all_diffs)}
    # models only one group has are left out of the totals, so the report can name them
    result["only_a"] = sorted(a.keys() - b.keys())
    result["only_b"] = sorted(b.keys() - a.keys())
    return result


# a number for a table cell: "–" when missing, signed for differences
def fmt(x, digits=0, signed=False):
    if x is None:
        return "–"
    x = round(x, digits) + 0.0  # + 0.0 turns -0.0 into 0.0, so it doesn't print as "-0"
    return f"{x:+.{digits}f}" if signed else f"{x:.{digits}f}"


# table cells for the bootstrap intervals: "12–75%" for a rate, "[-1, +14]" and "5%" for a Δ
def rate_ci_cell(ci):
    return "–" if ci is None else f"{ci[0]:.0%}–{ci[1]:.0%}"


def delta_ci_cells(ci):
    if ci is None:
        return "–", "–"
    low, high, p_not_better = ci
    return f"[{low:+d}, {high:+d}]", f"{p_not_better:.0%}"


# all tables of the report as markdown: one per group, then one per comparison
def report_markdown(loaded, results):
    lines = ["# Evaluation report", "",
             f"95% intervals are bootstrap intervals ({N_BOOTSTRAP} resamples of tasks, not attempts). "
             "P(Δ≤0) is the share of resamples in which the first group was not better.", ""]

    for label, scores in loaded.items():
        lines += [f"## {label}", "",
                  "| model | passes | rate | 95% CI | median s | timeout rate | solved at timeout | infra |",
                  "|---|---|---|---|---|---|---|---|"]
        for model, s in sorted(scores.items()):
            t = s["time"]
            lines.append(f"| {model} | {s['passes']}/{s['attempts']} | {s['rate']:.0%} | {rate_ci_cell(s.get('rate_ci'))} "
                         f"| {fmt(t['median_s'])} | {t['timeout_rate']:.0%} | {t['passed_at_timeout']} | {s['infra']} |")
        total_passes = sum(s["passes"] for s in scores.values())
        total_attempts = sum(s["attempts"] for s in scores.values())
        lines += [f"| **total** | {total_passes}/{total_attempts} | "
                  f"{total_passes / total_attempts if total_attempts else 0:.0%} | | | | | |", ""]

    for name, r in results.items():
        a, b = name.split(":")
        lines += [f"## {a} vs {b}", "",
                  f"Δ = {a} minus {b}; negative time and timeout differences mean {a} was faster.", "",
                  f"| model | {a} | {b} | Δ passes | Δ 95% CI | P(Δ≤0) | Δ median s | Δ timeout rate "
                  f"| wins ({a} better) | losses |",
                  "|---|---|---|---|---|---|---|---|---|---|"]
        for model, m in r["models"].items():
            timeout_delta = fmt(m["timeout_rate_delta"] * 100, signed=True) + " pp"
            ci, p = delta_ci_cells(m.get("delta_ci"))
            lines.append(f"| {model} | {m['passes_a']} | {m['passes_b']} | {m['delta']:+d} | {ci} | {p} "
                         f"| {fmt(m['median_s_delta'], signed=True)} | {timeout_delta} "
                         f"| {', '.join(m['wins']) or '–'} | {', '.join(m['losses']) or '–'} |")
        t = r["total"]
        ci, p = delta_ci_cells(t.get("delta_ci"))
        lines.append(f"| **total** | {t['passes_a']} | {t['passes_b']} | {t['delta']:+d} | {ci} | {p} | | | | |")
        if r["only_a"]:
            lines.append(f"\nOnly in {a}, not compared: {', '.join(r['only_a'])}")
        if r["only_b"]:
            lines.append(f"\nOnly in {b}, not compared: {', '.join(r['only_b'])}")
        lines.append("")

    return "\n".join(lines)


# print the report, and with out also save it as report.md and report.json
# (the json keeps every attempt row, so charts can be made from it later)
def write_report(loaded, results, out):
    text = report_markdown(loaded, results)
    print(text)
    if not out:
        return
    out = Path(out)
    out.mkdir(parents=True, exist_ok=True)
    (out / "report.md").write_text(text + "\n", encoding="utf-8")
    data = {"groups": loaded, "comparisons": results}
    # default=list: the skills sets aren't JSON, write them as lists
    (out / "report.json").write_text(json.dumps(data, indent=1, default=list) + "\n", encoding="utf-8")
    print(f"report written to {out}/report.md and report.json")


# groups: [(label, folder)] in the order given; comparisons: [(label_a, label_b)]
# without comparisons, every group is compared with the first one
def main(groups, comparisons, out):
    loaded = {}
    for label, folder in groups:
        if label in loaded:
            raise SystemExit(f"group label {label!r} is used twice")
        loaded[label] = load_group(folder)
        if not loaded[label]:
            print(f"warning [{label}]: no runs found in {folder}")
        check_group(label, loaded[label])

    labels = list(loaded)
    if not comparisons:
        comparisons = [(other, labels[0]) for other in labels[1:]]
    for a, b in comparisons:
        unknown = [x for x in (a, b) if x not in loaded]
        if unknown:
            raise SystemExit(f"--compare {a}:{b}: unknown group {', '.join(unknown)}; groups are {', '.join(labels)}")

    results = {f"{a}:{b}": compare(loaded[a], loaded[b]) for a, b in comparisons}
    write_report(loaded, results, out)
    return loaded, results


if __name__ == "__main__":
    import argparse
    p = argparse.ArgumentParser(description="Score groups of benchmark runs and compare them")
    p.add_argument("--group", nargs=2, metavar=("LABEL", "FOLDER"), action="append", required=True,
                   help="one group of runs (repeatable): LABEL is a short name you choose for the "
                        "condition, used in the report and in --compare (e.g. no_skills, library); "
                        "FOLDER holds one run per model, e.g. --group library results/part3/library/test_runs")
    p.add_argument("--compare", action="append", default=[], metavar="A:B",
                   help="compare the groups labelled A and B, as A minus B (repeatable), "
                        "e.g. --compare library:no_skills; default: every group vs the first")
    p.add_argument("--out", help="folder for report.md and report.json")
    args = p.parse_args()

    comparisons = []
    for pair in args.compare:
        if pair.count(":") != 1:
            p.error(f"--compare expects A:B, got {pair!r}")
        comparisons.append(tuple(pair.split(":")))

    main(args.group, comparisons, args.out)
