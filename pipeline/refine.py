from build import (group_failures, build_evidence, keep_draft_identity, lint_feedback, load_json,
    rewrite_feedback, call_claude, parse_skills, write_rejected, NAME_OK)
from lint import lint_skill, load_prompts
from library import load_library, render, save_skill, SKILLS_PATH
from build import RESULTS_DIR, ROOT, PROMPTS_DIR, REWRITE_TEMPLATE
from failure_summary import SUMMARY_FILE
import json
import re
import subprocess
from build import fill_template, MAX_ROUNDS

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
    size_before = len(render(load_library()))
    log = []
    for category, tasks in sorted(groups.items()):
        if categories and category not in categories:
            continue
        evidence = build_evidence(tasks, prompts, reference, reference_file.parent)
        print(f"== {category}: tasks {', '.join(sorted(tasks))}")
        log += refine_category(category, evidence, refine_template, rewrite_template, build_dir)

    # what this round changed and why, next to the prompts and replies
    (build_dir / "changes.json").write_text(json.dumps(log, indent=2, ensure_ascii=False), encoding="utf-8")
    # the library goes into a small context, so it shouldn't grow
    print(f"library: {size_before} -> {len(render(load_library()))} chars")


ACTIONS = ("update", "add", "remove")
SKILL_FIELDS = ("description", "sources", "reason", "body")   # needed by update and add


# Claude's reply (a JSON list of changes) -> checked change dicts; anything malformed
# is skipped with a message. update/remove must name an existing skill, add a new one.
# An update keeps the skill's own category and "always" mark, and merges its sources with the new ones.
# category None: an add takes the category from the reply (Step 4 escalations)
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
            skill_category = category or str(item.get("category", "")).strip()
            # written into the skill's header line, so a ':' or line break would break parse_skill
            if not NAME_OK.match(skill_category):
                print(f"   skipped add {name}: category {skill_category!r} is not snake_case")
                continue

        changes.append({
            "action": action,
            "name": name,
            "description": " ".join(str(item["description"]).split()),  # one line, for the header
            "category": skill_category,
            "sources": sources,
            "always": library[name].get("always", "") if action == "update" else "",
            "reason": " ".join(str(item["reason"]).split()),
            "body": str(item["body"]).strip(),
        })
    return changes


# Step 2 for one category: ask for changes -> rewrite the updates and adds -> lint -> save.
# Skills that fail lint go back to Claude with lint's problems, up to MAX_ROUNDS.
# Removes are carried out at the end. Returns one log entry per change, for changes.json.
def refine_category(category, evidence, refine_template, rewrite_template, build_dir):
    feedback = ""
    failed = []
    removes = []
    log = []
    for round_no in range(1, MAX_ROUNDS + 1):
        label = f"{category}_r{round_no}"
        # loaded every round, so a second round sees what the first one saved
        library = load_library()

        prompt = fill_template(refine_template, category, evidence, render(library), feedback)
        changes = parse_actions(call_claude(build_dir, f"{label}_refine", prompt), category, library)
        edits = [c for c in changes if c["action"] != "remove"]
        removes += [c for c in changes if c["action"] == "remove"]
        print(f"   round {round_no}: {len(edits)} updates/adds, {len(removes)} removes so far")
        if not edits:
            failed = []
            break

        # the rewrite sees only the skill fields, not action/reason
        shown = [{k: e[k] for k in ("name", "category", "sources", "description", "body")} for e in edits]
        rewrite_prompt = (rewrite_template
                          .replace("{LINT_FEEDBACK}", rewrite_feedback(failed) if round_no > 1 else "")
                          .replace("{SKILLS}", json.dumps(shown, indent=2, ensure_ascii=False)))
        rewritten = parse_skills(call_claude(build_dir, f"{label}_rewrite", rewrite_prompt), category)
        rewritten = keep_draft_identity(rewritten, edits)
        # parse_skills sets every category to this one: take category, action and reason from the edit
        by_name = {e["name"]: e for e in edits}
        for skill in rewritten:
            for key in ("category", "action", "reason"):
                skill[key] = by_name[skill["name"]][key]
        print(f"   round {round_no}: {len(rewritten)} after the rewrite")

        passed, failed = lint_changes(rewritten)
        for skill in passed:
            path = save_skill(skill)
            print(f"   {skill['action']}d {skill['name']} -> {path.relative_to(ROOT)}")
            log.append(log_entry(category, skill, "saved"))
        for skill, problems in failed:
            print(f"   failed lint: {skill['name']}")
            for problem in problems:
                print(f"      {problem}")

        if not failed:
            break
        feedback = lint_feedback(failed)

    write_rejected(failed, build_dir)
    for skill, problems in failed:
        log.append(log_entry(category, skill, "rejected", problems))

    for change in removes:
        path = SKILLS_PATH / f"{change['name']}.md"
        if path.exists():
            path.unlink()
            print(f"   removed {change['name']}: {change['reason']}")
            log.append(log_entry(category, change, "removed"))

    saved = sum(1 for entry in log if entry["status"] == "saved")
    print(f"   {category}: {saved} saved, {len(failed)} rejected, "
          f"{sum(1 for e in log if e['status'] == 'removed')} removed")
    return log


# lint each changed skill; "already exists" is only a problem for an add,
# since an update is meant to replace the existing file. An update isn't blamed for problems the skill
# already had: the skills of skills-adv weren't made with lint, and nearly all have some
def lint_changes(skills):
    library = load_library()
    passed, failed = [], []
    for skill in skills:
        problems = lint_skill(skill)
        if skill["name"] in library:
            if skill["action"] == "add":
                problems.append("a skill with this name already exists in the library")
            else:
                known = lint_skill(library[skill["name"]])
                problems = [p for p in problems if p not in known]
        if problems:
            failed.append((skill, problems))
        else:
            passed.append(skill)
    return passed, failed


# one line of changes.json
def log_entry(category, change, status, problems=None):
    entry = {"category": category, "action": change["action"], "name": change["name"],
             "reason": change.get("reason", ""), "status": status}
    if problems:
        entry["problems"] = problems
    return entry


if __name__ == "__main__":
    import argparse
    p = argparse.ArgumentParser(description="Refine the skills library from the failing train tasks of one round")
    p.add_argument("--run_ids", nargs="+", required=True,
                   help="train runs with the current library, relative to results/, one per model, "
                        "e.g. part2/round0/train_runs/qwen3-5-4b_2026-11-30T11-14-07")
    p.add_argument("--reference_run", required=True,
                   help="run of the frontier model (e.g. Opus) whose passed chats are shown as examples")
    p.add_argument("--round", type=int, required=True,
                   help="round number; prompts, replies and changes.json go to results/part2/round<N>/build/")
    p.add_argument("--categories", nargs="+",
                   choices=["load", "segment", "measure", "view", "export"],
                   help="only refine these categories (default: all)")
    args = p.parse_args()

    summary_files = []
    for run_id in args.run_ids:
        path = RESULTS_DIR / run_id / SUMMARY_FILE
        if not path.exists():
            p.error(f"no {SUMMARY_FILE} in {path.parent}, run failure_summary.py on it first")
        summary_files.append(path)

    reference_file = RESULTS_DIR / args.reference_run / SUMMARY_FILE
    if not reference_file.exists():
        p.error(f"no {SUMMARY_FILE} in {reference_file.parent}, run failure_summary.py on it first")

    main(summary_files, reference_file, args.round, categories=args.categories)
