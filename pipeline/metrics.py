from pathlib import Path
from failure_summary import load_records, group_by_task, INFRA_ERRORS,

def load_run(path):
    return load_records(path)
