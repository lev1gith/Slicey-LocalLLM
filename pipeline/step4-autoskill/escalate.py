# Step 4: escalates one failed request in benchmark mode: local "before" runs, the frontier model's redo
# without skills, a new or updated skill from both chats, then "after" runs of the local model with a
# candidate library. Records every step in the ledger. Calls Claude (claude -p) and runs the benchmark.
import shutil
import subprocess
import sys
import time
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent.parent))   # pipeline/, for build and refine_round
from build import ROOT, RESULTS_DIR, trim_chat
from refine_round import find_runs
from metrics import load_run, split_infra


# runs one task with the benchmark runner and moves the new run folder into dest; returns its path.
# skills: a library folder, or None for no skills
def run_task(model, task_id, repeats, skills, dest):
    command = [sys.executable, "runner/run_benchmark.py",
               "--model", model, "--tasks", task_id, "--repeats", str(repeats)]
    if skills:
        command += ["--skills", str(skills)]
    start = time.time()
    try:
        subprocess.run(command, cwd=ROOT, check=True)
    except (subprocess.CalledProcessError, FileNotFoundError):
        raise SystemExit(f"benchmark failed for {model} on task {task_id}")

    # the runner writes to the top of results/: take its newest folder for this model,
    # only if it changed after start (so an older run is never moved by mistake)
    new = find_runs(RESULTS_DIR, [model]).get(model)
    if new is None or (RESULTS_DIR / new).stat().st_mtime < start:
        raise SystemExit(f"couldn't find the new run folder for {model} in {RESULTS_DIR}")

    dest = Path(dest)
    dest.mkdir(parents=True, exist_ok=True)
    return Path(shutil.move(str(RESULTS_DIR / new), str(dest / Path(new).name)))


# (passes, attempts) of one run, infra errors ignored
def passes(run_dir):
    counted, _ = split_infra(load_run(Path(run_dir)))
    return (sum(bool(r.get("passed")) for r in counted), len(counted))


# the shortened chat of the run's first attempt that passed or failed
# for the skill prompt, None if run has no such attempt or its chat log is missing
def pick_chat(run_dir, passed):
    run_dir = Path(run_dir)   # also accepts a string path
    counted, _ = split_infra(load_run(run_dir))
    for attempt in counted:
        if bool(attempt.get("passed")) == passed and attempt.get("chat_log"):
            log = run_dir / attempt["chat_log"]
            if not log.exists():
                continue   # e.g. a crashed attempt: try the next one
            return trim_chat(log.read_text(encoding="utf-8"))
    return None
