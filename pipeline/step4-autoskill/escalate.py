# Step 4: escalates one failed request in benchmark mode: local "before" runs, the frontier model's redo
# without skills, a new or updated skill from both chats, then "after" runs of the local model with a
# candidate library. Records every step in the ledger. Calls Claude (claude -p) and runs the benchmark.
import shutil
import subprocess
import sys
import time
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent.parent))   # pipeline/, for build and refine_round
from build import ROOT, RESULTS_DIR
from refine_round import find_runs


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
