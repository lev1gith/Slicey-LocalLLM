from pathlib import Path
import sys
PIPELINE_DIR = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(PIPELINE_DIR))   # metrics.py lives in pipeline/
from metrics import load_run, run_score

# a group is just a collection of model runs with a certain condition, eg group a: used final skills library fully loaded, group b: used initial library

# returns: {model: score} for a group
def load_group(folder):
    group_result = {}
    for result_file in sorted(Path(folder).glob("*/results.jsonl")):
        run_dir = result_file.parent
        score = run_score(load_run(run_dir))
        model_name = score["model"]
        if model_name in group_result:
            print(f"Error model: {model_name} already in {folder} ")
            continue
        group_result[model_name] = score
    return group_result

def check_group(label, scores, records):
    pass


def compare(a,b):
    pass
