# Step 4: measures the judge (judge.py + skills/prompts/judge.md) against the hand-written checks.
# Picks finished attempts with a check result from saved runs, rebuilds their scene text in a separate
# headless Slicer, asks the judge about each and reports where it disagrees with the check.
# Calls Claude (sonnet) once per scene; rerun it after each edit of judge.md (picks and texts are reused).
import argparse
import json
import random
import subprocess
import sys
from datetime import datetime
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
RESULTS_DIR = ROOT / "results"
TUNING_DIR = RESULTS_DIR / "judge_tuning"
TEST_FILES = ROOT / "checks" / "test_files"
SLICER = "/Applications/3D Slicer 5.13.0 2026-10-30.app/Contents/MacOS/Slicer"
PER_VERDICT = 20    # failed and passed attempts per set
MAX_PER_TASK = 3    # per task and check result, so no single task dominates a set
# live judging sees the original file paths; a reloaded .mrb only has paths into the bundle
MRB_NOTE = ("(This scene was reloaded from a saved .mrb bundle, so the file names of storage nodes point "
            "into the bundle, not to the files the request named.)\n\n")


# up to PER_VERDICT failed and passed attempts for one set: finished, with a check result and a saved
# scene, from tasks that write no files (their outputs/ files were overwritten by later attempts).
# Odd task ids make the "tune" set, even ids the "final" set, so the final number comes from unseen tasks
def pick_scenes(set_name, prompts):
    export_tasks = {task_id for task_id, prompt in prompts.items() if "outputs/" in prompt}
    parity = 1 if set_name == "tune" else 0
    found = []
    for results in sorted(RESULTS_DIR.glob("**/results.jsonl")):
        run_dir = results.parent
        for line in results.read_text(encoding="utf-8").splitlines():
            record = json.loads(line) if line.strip() else {}
            task_id = record.get("task_id")
            if (record.get("outcome") != "finished" or record.get("passed") is None
                    or task_id not in prompts or task_id in export_tasks or int(task_id) % 2 != parity
                    or not record.get("scene_file") or not (run_dir / record["scene_file"]).exists()):
                continue
            found.append({"run_dir": str(run_dir.relative_to(ROOT)), "task_id": task_id,
                          "repeat": record.get("repeat"), "scene_file": record["scene_file"],
                          "checks_passed": record["passed"]})

    random.Random(0).shuffle(found)
    picked, per_task, per_verdict = [], {}, {True: 0, False: 0}
    for row in found:
        key = (row["task_id"], row["checks_passed"])
        if per_task.get(key, 0) < MAX_PER_TASK and per_verdict[row["checks_passed"]] < PER_VERDICT:
            per_task[key] = per_task.get(key, 0) + 1
            per_verdict[row["checks_passed"]] += 1
            picked.append(row)
    return picked


# runs inside the headless Slicer: loads each picked scene and writes its text to scenes/NNN.txt.
# A scene that fails to load is printed and skipped; the judge step then gives it no verdict
def write_scene_texts(set_dir):
    import runpy
    import slicer
    sys.path.insert(0, str(ROOT / "pipeline"))
    from lint import load_prompts
    prompts = {task["id"]: task["prompt"] for task in load_prompts()}
    scene_text = runpy.run_path(str(Path(__file__).resolve().parent / "scene_text.py"))["scene_text"]
    rows = [json.loads(line) for line in (set_dir / "picked.jsonl").read_text(encoding="utf-8").splitlines()]
    (set_dir / "scenes").mkdir(exist_ok=True)
    for n, row in enumerate(rows):
        try:
            slicer.mrmlScene.Clear(0)
            slicer.util.loadScene(str(ROOT / row["run_dir"] / row["scene_file"]))
            request = prompts[row["task_id"]].replace("{TEST_FILES}", str(TEST_FILES))
            text = MRB_NOTE + scene_text(TEST_FILES / "outputs", request)   # as the worker builds it
            (set_dir / "scenes" / f"{n:03d}.txt").write_text(text, encoding="utf-8")
        except Exception as e:
            print(f"scene {n} ({row['run_dir']}/{row['scene_file']}) failed: {e!r}")


# prints every disagreement with the judge's reason, then the counts; returns the counts
def report(rows):
    counts = {"agree": 0, "false pass": 0, "false fail": 0, "no verdict": 0}
    for row in rows:
        verdict = row["judge"]["passed"]
        if verdict is None:
            kind = "no verdict"
        elif verdict == row["checks_passed"]:
            kind = "agree"
        else:
            kind = "false pass" if verdict else "false fail"
        counts[kind] += 1
        if kind != "agree":
            reason = row["judge"].get("error") or row["judge"]["reason"]
            print(f"{kind}: task {row['task_id']} rep {row['repeat']} in {row['run_dir']}: {reason}")

    judged = len(rows) - counts["no verdict"]
    passed = sum(row["checks_passed"] for row in rows)
    print(f"\n{len(rows)} scenes ({passed} passed the check): "
          + ", ".join(f"{count} {kind}" for kind, count in counts.items())
          + f"; agreement {counts['agree']}/{judged}")
    return counts


# picks the set's scenes and builds their texts the first time, then judges every scene and reports.
# Each judge round is saved as judged_<time>.jsonl in results/judge_tuning/<set>/
def main(set_name):
    sys.path.insert(0, str(ROOT / "pipeline"))
    from lint import load_prompts
    from judge import judge, no_verdict

    prompts = {task["id"]: task["prompt"] for task in load_prompts()}
    set_dir = TUNING_DIR / set_name
    picked_file = set_dir / "picked.jsonl"
    if not picked_file.exists():
        set_dir.mkdir(parents=True, exist_ok=True)
        rows = pick_scenes(set_name, prompts)
        picked_file.write_text("".join(json.dumps(row) + "\n" for row in rows), encoding="utf-8")
    rows = [json.loads(line) for line in picked_file.read_text(encoding="utf-8").splitlines()]

    if not (set_dir / "scenes").is_dir():
        print(f"building the scene texts of {len(rows)} scenes in a headless Slicer...")
        subprocess.run([SLICER, "--no-main-window", "--no-splash", "--python-script", str(Path(__file__).resolve()),
                        "--scenes", str(set_dir)], check=True)

    for n, row in enumerate(rows):
        text_file = set_dir / "scenes" / f"{n:03d}.txt"
        request = prompts[row["task_id"]].replace("{TEST_FILES}", str(TEST_FILES))
        if text_file.exists():
            row["judge"] = judge(request, text_file.read_text(encoding="utf-8"))
        else:
            row["judge"] = no_verdict("no scene text")
        print(f"{n + 1}/{len(rows)} task {row['task_id']}: check {row['checks_passed']}, judge {row['judge']['passed']}")

    out = set_dir / f"judged_{datetime.now():%Y-%m-%dT%H-%M-%S}.jsonl"
    out.write_text("".join(json.dumps(row, ensure_ascii=False) + "\n" for row in rows), encoding="utf-8")
    print(f"saved {out}")
    return report(rows)


# python3 pipeline/step4-autoskill/tune_judge.py tune
if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Step 4: compare the judge with the checks on saved scenes")
    parser.add_argument("set", nargs="?", choices=["tune", "final"],
                        help="tune: odd task ids, for editing judge.md; final: even ids, run once at the end")
    parser.add_argument("--scenes", type=Path, help="set folder; only used by the script itself, inside Slicer")
    args = parser.parse_args()
    if args.scenes:
        import slicer
        code = 1
        try:
            write_scene_texts(args.scenes)
            code = 0
        finally:
            slicer.util.exit(code)
    elif args.set:
        main(args.set)
    else:
        parser.error("give a set: tune or final")
