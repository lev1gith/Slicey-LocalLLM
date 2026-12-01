from build import (group_failures, build_evidence, keep_draft_identity, lint_feedback, load_json,
    rewrite_feedback, call_claude, parse_skills, write_rejected, NAME_OK)
from lint import lint_skill, load_prompts
from library import load_library, render, save_skill, SKILLS_PATH
from build import RESULTS_DIR, ROOT, PROMPTS_DIR, REWRITE_TEMPLATE
from failure_summary import SUMMARY_FILE
import json
import re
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


ACTIONS = ("update", "add", "remove")
SKILL_FIELDS = ("description", "sources", "reason", "body")   # needed by update and add


# Claude's reply (a JSON list of changes) -> checked change dicts; anything malformed
# is skipped with a message. update/remove must name an existing skill, add a new one.
# An update keeps the skill's own category and merges its sources with the new ones.
def parse_actions(reply, category, library):
    text = reply.strip()
    text = re.sub(r"^```(?:json)?\s*\n", "", text)   # fences, in case Claude added them anyway
    text = re.sub(r"\n```\s*$", "", text)
    try:
        items = json.loads(text)
    except ValueError as e:
        print(f"   reply is not valid JSON: {e}")
        return []
    if not isinstance(items, list):
        print(f"   reply is not a JSON list but {type(items).__name__}")
        return []

    changes = []
    for i, item in enumerate(items):
        if not isinstance(item, dict):
            print(f"   skipped item {i}: not an object")
            continue
        action = item.get("action")
        name = str(item.get("name", "")).strip()
        if action not in ACTIONS:
            print(f"   skipped item {i}: unknown action {action!r}")
            continue
        if not NAME_OK.match(name):
            print(f"   skipped item {i}: name {name!r} is not snake_case")
            continue
        if action in ("update", "remove") and name not in library:
            print(f"   skipped {action} {name}: no such skill in the library")
            continue
        if action == "add" and name in library:
            print(f"   skipped add {name}: a skill with this name already exists")
            continue

        if action == "remove":
            if not item.get("reason"):
                print(f"   skipped remove {name}: no reason given")
                continue
            changes.append({"action": "remove", "name": name,
                            "reason": " ".join(str(item["reason"]).split())})
            continue

        missing = [key for key in SKILL_FIELDS if not item.get(key)]
        if missing:
            print(f"   skipped {action} {name}: missing {', '.join(missing)}")
            continue
        sources = item["sources"]
        if not isinstance(sources, list):
            sources = [sources]
        sources = [str(s).strip() for s in sources]
        if action == "update":
            skill_category = library[name]["category"]
            sources = sorted(set(library[name]["sources"]) | set(sources))
        else:
            skill_category = category

        changes.append({
            "action": action,
            "name": name,
            "description": " ".join(str(item["description"]).split()),  # one line, for the header
            "category": skill_category,
            "sources": sources,
            "reason": " ".join(str(item["reason"]).split()),
            "body": str(item["body"]).strip(),
        })
    return changes


def refine_category(category, evidence, refine_template, rewrite_template, build_dir):
    pass
