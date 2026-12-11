from pathlib import Path
import sys
PIPELINE_DIR = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(PIPELINE_DIR))   # metrics.py lives in pipeline/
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
        model_name = score["model"]
        if model_name in group_result:
            print(f"Warning model: {model_name} already in {folder}, skipping {run_dir.name}")
            continue
        group_result[model_name] = score
    return group_result

def check_group(label, scores):
    pass


def compare(a,b):
    pass
