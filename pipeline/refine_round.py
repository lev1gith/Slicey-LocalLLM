from refine import main as refine_main
from gate import run_gate
from failure_summary import main as summarize, load_records, load_splits, SUMMARY_FILE, RESULTS_DIR
from build import ROOT
import json, shutil, subprocess, sys, time
from metrics import split_infra

REPEATS = 3   # attempts per task in every val and train run
# the models Step 2 refines for, as named in Slicey (and in results.jsonl)
LOCAL_MODELS = ["qwen3-5-4b", "nvidia/nemotron-3-nano-4b", "mistralai/ministral-3-3b", "llama-3.2-3b-instruct"]
REFERENCE_RUN = "Opus 5.5_2026-11-29T12-34-07"   # Opus run from Step 1, without skills

# one round of refinement: refine -> val runs -> gate -> (keep) train runs -> git commands.
# Resumable: every step is skipped if its output already exists.
def main(round_no, models, reference_run):
    base = base_round(round_no)
    out = round_dir(round_no)
    print(f"Round: {round_no} starts from: round {base}")

    # 1. evidence: the base round's train runs, complete, one per model, with summaries
    train = find_runs(round_dir(base) / "train_runs", models)
    for model in models:
        if model not in train:
            raise SystemExit(f"no train run for {model} in {round_dir(base) / 'train_runs'}")
        run = train[model]
        if not is_complete(RESULTS_DIR / run, "train"):
            raise SystemExit(f"train run {run} is incomplete, rerun it first")
        if not (RESULTS_DIR / run / SUMMARY_FILE).exists():
            summarize(RESULTS_DIR / run)

    # 2. refine (skipped on resume: the library then has uncommitted changes and refine would stop)
    if (out / "build" / "changes.json").exists():
        print(f"refine already done ({out / 'build' / 'changes.json'}), skipping")
    else:
        summary_files = [RESULTS_DIR / run / SUMMARY_FILE for run in train.values()]
        reference_file = RESULTS_DIR / reference_run / SUMMARY_FILE
        if not reference_file.exists():
            raise SystemExit(f"no {SUMMARY_FILE} in {reference_file.parent}")
        refine_main(summary_files, reference_file, round_no)

    # 3. val runs with the new library
    new = run_missing(models, "val", out / "validation_runs")

    # 4. gate: base round's val runs vs this round's
    gate_file = out / "gate.json"
    if gate_file.exists():
        result = json.loads(gate_file.read_text(encoding="utf-8"))
        print(f"gate already done: {result['decision'].upper()}, {result['reason']}")
    else:
        old = find_runs(round_dir(base) / "validation_runs", models)
        missing = [m for m in models if m not in old]
        if missing:
            raise SystemExit(f"no val run in {round_dir(base) / 'validation_runs'} for {', '.join(missing)}")
        result = run_gate(list(old.values()), list(new.values()), round_no)

    # 5. keep: train runs with the new library = evidence for the next round
    if result["decision"] == "keep":
        run_missing(models, "train", out / "train_runs")

    print_git_commands(result, round_no)


# for each model, the complete run of this split in dest, running the benchmark if
# there is none yet (an incomplete run from a crash is left there and run again)
def run_missing(models, split, dest):
    runs = {}
    for model in models:
        run = find_runs(dest, [model]).get(model)
        if run and is_complete(RESULTS_DIR / run, split):
            print(f"{split} run for {model} already done: {run}")
        else:
            run = run_benchmark(model, split, dest)
        runs[model] = run
    return runs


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


# True if the run has every task of the split REPEATS times without infra errors;
# a crashed run, or one with worker/request/code errors, isn't complete
def is_complete(run_dir, split):
    if not (run_dir / "results.jsonl").is_file():
        return False
    expected = len(load_splits()[split]) * REPEATS
    counted, _ = split_infra(load_records(run_dir))
    return len(counted) >= expected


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


if __name__ == "__main__":
    import argparse
    p = argparse.ArgumentParser(description="Run one refinement round: refine -> val runs -> gate -> "
                                            "(keep) train runs. Rerun the same command to resume.")
    p.add_argument("--round", type=int, required=True,
                   help="round number (1, 2, ...); everything goes to results/part2/round<N>/")
    p.add_argument("--models", nargs="+", default=LOCAL_MODELS,
                   help="the models whose runs the round uses (refine evidence, val, gate, train), "
                        "named as in Slicey; use the same set every round "
                        f"(default: all local models: {' '.join(LOCAL_MODELS)})")
    p.add_argument("--reference_run", default=REFERENCE_RUN,
                   help=f"frontier run whose passed chats are shown as examples (default: {REFERENCE_RUN})")
    args = p.parse_args()
    if args.round < 1:
        p.error("--round must be 1 or more (round 0 is the skills-v1 library)")

    main(args.round, args.models, args.reference_run)
