from build import (group_failures, build_evidence, keep_draft_identity, lint_feedback, load_json,
    rewrite_feedback, call_claude, parse_skills, write_rejected)
from lint import lint_skill, load_prompts
from library import load_library, render, save_skill, SKILLS_PATH
from build import RESULTS_DIR, ROOT, PROMPTS_DIR, REWRITE_TEMPLATE
from failure_summary import SUMMARY_FILE
import json
import subprocess

REFINE_TEMPLATE = PROMPTS_DIR / "refine_skills.md"


# one refinement round: check if library is committed, refine each category
# from train failures, prompts, replies and rejected skills go to build/
def main(summary_files, reference_file, round_no, categories=None):
    try:
        # runs git status, to make sure the library versions are committed
        status = subprocess.run(["git", "status", "--porcelain", "skills/library"], cwd=ROOT, capture_output=True, text=True, check=True)
    except (subprocess.CalledProcessError, FileNotFoundError):
        raise SystemExit("Error couldn't check library version")

    if status.stdout.strip():
        raise SystemExit("skills/library has uncommitted changes, commit or revert them first")

    summaries = [load_json(f) for f in summary_files]
    reference = load_json(reference_file)
    groups = group_failures(summaries)
    prompts = {t["id"]: t["prompt"] for t in load_prompts()}
    refine_template = REFINE_TEMPLATE.read_text(encoding="utf-8")
    rewrite_template = REWRITE_TEMPLATE.read_text(encoding="utf-8")

    build_dir = RESULTS_DIR / "part2" / f"round{round_no}" / "build"
    build_dir.mkdir(parents=True, exist_ok=True)
    print(f"Refine --> {build_dir}")
    for category, tasks in sorted(groups.items()):
        if categories and category not in categories:
            continue
        evidence = build_evidence(tasks, prompts, reference, reference_file.parent)
        print(f"== {category}: tasks {', '.join(sorted(tasks))}")
        refine_category(category, evidence, refine_template, rewrite_template, build_dir)


def parse_actions(reply, category):
    pass


def refine_category(category, evidence, refine_template, rewrite_template, build_dir):
    pass
