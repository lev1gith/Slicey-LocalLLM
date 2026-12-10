from pathlib import Path
import sys
PIPELINE_DIR = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(PIPELINE_DIR))
import json
import subprocess
import datetime
from refine_round import find_runs, is_complete, run_benchmark, LOCAL_MODELS, REPEATS
from failure_summary import RESULTS_DIR
from build import ROOT
from library import load_library, render


EXTRA_MODELS = []
MODELS = LOCAL_MODELS + EXTRA_MODELS
RUN_CONDITIONS = {"no_skills": {"skills": ""}, "library": {"skills": "skills/library"}}
SPLIT = "test"
OUT = RESULTS_DIR / "part3"

def main(models, dry_run):
    check_frozen()
    write_manifest()
    for condition in RUN_CONDITIONS:
        dest = OUT / condition / "test_runs"
        for model in models:
            run = find_runs(dest, [model]).get(model)
            if run and is_complete(RESULTS_DIR / run, SPLIT):
                print("done")
                continue
            if dry_run:
                print(f"would run: {model}")
                continue

            run_benchmark(model, SPLIT, dest, skills=RUN_CONDITIONS[condition]["skills"])

def check_frozen():
    pass


def write_manifest(commit, tag, conditions, models):
    pass
