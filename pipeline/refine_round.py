from refine import main as refine_main
from gate import run_gate
from failure_summary import main as summarize, load_records, load_splits, SUMMARY_FILE, RESULTS_DIR
from build import ROOT
import json, shutil, subprocess, sys, time

REPEATS = 3   # attempts per task in every val and train run

# one round of refinement, skills edit + test to keep or revert

def main(round_no, models, reference_run):
    log = refine_main(SUMMARY_FILE, reference_run, round_no)

    gate_result = run_gate()


# turn round number to path
def round_dir(round_no):
    return RESULTS_DIR / "part2" / f"round{round_no}"


# the round whose library the new round starts from:
# the last round whose gate kept its library, or round 0 (skills-v1) if none was kept
def base_round(round_no):
    for k in range(round_no - 1, 0, -1):
        gate_file = round_dir(k) / "gate.json"
        if gate_file.exists():
            gate = json.loads(gate_file.read_text(encoding="utf-8"))
            if gate["decision"] == "keep":
                return k
    return 0


# return {model: run_id} for the runs in one folder, where run_id is relative to results/
def find_runs(folder, models):
    runs = {}
    if not folder.is_dir():
        return runs
    for model in models:
        prefix = model.replace("/", "_") + "_"   # run folders are <model>_<timestamp>
        matches = sorted(d for d in folder.iterdir() if d.is_dir() and d.name.startswith(prefix))
        if not matches:
            continue   # no run yet for this model
        runs[model] = str(matches[-1].relative_to(RESULTS_DIR))   # newest timestamp
    return runs


# True if the run has every task of the split REPEATS times; a crashed or stopped run doesn't
# (infra errors are records too, so they count as attempts)
def is_complete(run_dir, split):
    if not (run_dir / "results.jsonl").is_file():
        return False
    expected = len(load_splits()[split]) * REPEATS
    return len(load_records(run_dir)) >= expected


# run the benchmark for one model on one split with the current library,
# then move the new run folder from results/ into dest; returns its run id
def run_benchmark(model, split, dest):
    print(f"== benchmark {model} ({split}) -> {dest.relative_to(RESULTS_DIR)}")
    start = time.time()
    try:
        subprocess.run([sys.executable, "runner/run_benchmark.py",
                        "--model", model,
                        "--split", split,
                        "--skills", "skills/library",
                        "--repeats", str(REPEATS)],
                       cwd=ROOT, check=True)
    except (subprocess.CalledProcessError, FileNotFoundError):
        raise SystemExit(f"benchmark failed for {model} ({split}); rerun the round to resume")

    # the runner writes to the top of results/: take its newest folder for this model,
    # only if it changed after start (so an older run is never moved by mistake)
    new = find_runs(RESULTS_DIR, [model]).get(model)
    if new is None or (RESULTS_DIR / new).stat().st_mtime < start:
        raise SystemExit(f"couldn't find the new run folder for {model} in {RESULTS_DIR}")

    dest.mkdir(parents=True, exist_ok=True)
    shutil.move(str(RESULTS_DIR / new), str(dest / new))
    return str((dest / new).relative_to(RESULTS_DIR))


# print the git commands for the gate's decision (this script never runs git itself):
# keep -> commit and tag the new version, revert -> throw the candidate library away
def print_git_commands(result, round_no):
    kept = 0
    for k in range(1, round_no + 1):
        gate_file = round_dir(k) / "gate.json"
        if gate_file.exists() and json.loads(gate_file.read_text(encoding="utf-8"))["decision"] == "keep":
            kept += 1
    version = f"skills-v{1 + kept}"   # v1 is round 0

    print()
    if result["decision"] == "keep":
        print(f"KEEP: the library is now {version}. Commit and tag it:")
        print("  git add skills/library")
        print(f'  git commit -m "(#6) {version}: round {round_no} kept '
              f'({result["old_total"]} -> {result["new_total"]} val passes)"')
        print(f"  git tag {version}")
    else:
        print(f"REVERT: throw the candidate away, the library stays {version}:")
        print("  git checkout -- skills/library")
        print("  git clean -fd skills/library   # removes the skills this round added")
        print(f"The next round starts from {version} again.")
