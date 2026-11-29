from pathlib import Path
import json


RESULTS_DIR = Path(__file__).resolve().parent.parent / "results"

def main(frontier_files, reference_file):
    frontiers = [load_json(f) for f in frontier_files]
    reference = load_json(reference_file)


def load_json(path):
    return json.loads(path.read_text(encoding="utf-8"))


if __name__ == "__main__":
    import argparse
    p = argparse.ArgumentParser(description="Write skills from the failing train tasks of one or more runs")
    p.add_argument("--run_ids", nargs="+", required=True,
                   help="one or more run folder names in results/, e.g. qwen3-5-4b_2026-11-26T23-28-28")
    p.add_argument("--reference_run", required=True,
                   help="run of the frontier model (e.g. Opus) whose passed chats are shown as examples")

    args = p.parse_args()

    frontier_files = []
    for run_id in args.run_ids:
        path = RESULTS_DIR / run_id / "frontier.json"
        if not path.exists():
            p.error(f"no frontier.json in {path.parent}, run frontier.py on it first")
        frontier_files.append(path)

    reference_file = RESULTS_DIR / args.reference_run / "frontier.json"
    if not reference_file.exists():
        p.error(f"no frontier.json in {reference_file.parent}, run frontier.py on it first")

    main(frontier_files, reference_file)
