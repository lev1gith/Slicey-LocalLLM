import json
from pathlib import Path

RESULTS_DIR = Path(__file__).resolve().parent.parent / "results"

def main(input_folder):
    pass



if __name__ == "__main__":
    import argparse
    p = argparse.ArgumentParser(description="List failing train tasks from benchmark run")
    p.add_argument("--run_id", required=True,
                   help="run folder name in results/, e.g. qwen3-5-4b_2026-11-26T23-28-28")

    args = p.parse_args()
    path = RESULTS_DIR / args.run_id

    if not (path / "results.jsonl").exists():
        p.error(f"no results.jsonl in {path}")

    main(input_folder=path)
