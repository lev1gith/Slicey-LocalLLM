# Step 4: escalates one failed request in benchmark mode: local "before" runs, the frontier model's redo
# without skills, a new or updated skill from both chats, then "after" runs of the local model with a
# candidate library. Records every step in the ledger. Calls Claude (claude -p) and runs the benchmark.
import json
import shutil
import subprocess
import sys
import time
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent.parent))   # pipeline/, for build and refine_round
from build import (ROOT, RESULTS_DIR, PROMPTS_DIR, REWRITE_TEMPLATE, MAX_ROUNDS, trim_chat, call_claude,
                   keep_draft_identity, lint_feedback, parse_skills)
from refine_round import find_runs
from refine import parse_actions, lint_changes, rewrite_feedback
from metrics import load_run, split_infra
from library import load_library, render, save_skill, SKILLS_PATH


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


# (passes, attempts) of one run, infra errors ignored
def passes(run_dir):
    counted, _ = split_infra(load_run(Path(run_dir)))
    return (sum(bool(r.get("passed")) for r in counted), len(counted))


# the shortened chat of the run's first attempt that passed or failed
# for the skill prompt, None if run has no such attempt or its chat log is missing
def pick_chat(run_dir, passed):
    run_dir = Path(run_dir)   # also accepts a string path
    counted, _ = split_infra(load_run(run_dir))
    for attempt in counted:
        if bool(attempt.get("passed")) == passed and attempt.get("chat_log"):
            log = run_dir / attempt["chat_log"]
            if not log.exists():
                continue   # e.g. a crashed attempt: try the next one
            return trim_chat(log.read_text(encoding="utf-8"))
    return None


# one new or updated skill from the failed local chat and the frontier's chat: draft, generalization
# rewrite, lint, with a redraft if lint rejects it. Returns the skill unsaved, or None.
# revision: what went wrong in the "after" runs of the previous try, for the second try
def write_skill(request, local_chat, frontier_chat, esc_id, category, build_dir, revision=""):
    build_dir = Path(build_dir)
    build_dir.mkdir(parents=True, exist_ok=True)
    library = load_library()
    base = ((PROMPTS_DIR / "escalate_skill.md").read_text(encoding="utf-8")
            .replace("{REQUEST}", request)
            .replace("{LOCAL_CHAT}", local_chat)
            .replace("{FRONTIER_CHAT}", frontier_chat)
            .replace("{REVISION_FEEDBACK}", revision)
            .replace("{EXISTING_SKILLS}", render(library))
            .replace("{ESCALATION_ID}", esc_id))
    rewrite_template = REWRITE_TEMPLATE.read_text(encoding="utf-8")

    feedback = ""
    failed = []
    for round_no in range(1, MAX_ROUNDS + 1):
        label = f"{esc_id}_r{round_no}"
        prompt = base.replace("{LINT_FEEDBACK}", feedback)
        changes = parse_actions(call_claude(build_dir, f"{label}_skill", prompt), category, library)
        # the prompt asks for exactly one change; keep the first add/update if it sent more
        edits = [c for c in changes if c["action"] != "remove"][:1]
        if not edits:
            print(f"   round {round_no}: no usable add/update in the reply")
            return None

        shown = [{k: e[k] for k in ("name", "category", "sources", "description", "body")} for e in edits]
        rewrite_prompt = (rewrite_template
                          .replace("{LINT_FEEDBACK}", rewrite_feedback(failed) if round_no > 1 else "")
                          .replace("{SKILLS}", json.dumps(shown, indent=2, ensure_ascii=False)))
        rewritten = parse_skills(call_claude(build_dir, f"{label}_rewrite", rewrite_prompt), category)
        rewritten = keep_draft_identity(rewritten, edits)
        if not rewritten:
            print(f"   round {round_no}: the rewrite returned no usable skill")
            return None
        # parse_skills sets the category to the argument: take category, action and reason from the draft
        skill = rewritten[0]
        for key in ("category", "action", "reason"):
            skill[key] = edits[0][key]

        passed, failed = lint_changes([skill])
        if passed:
            print(f"   round {round_no}: {skill['action']} {skill['name']} passed lint")
            return skill
        for problem in failed[0][1]:
            print(f"   failed lint: {skill['name']}: {problem}")
        feedback = lint_feedback(failed)
    return None


# the library the "after" runs use: a copy of base plus the new or updated skill, in esc_dir/library.
# skills/library itself is never changed here. Returns the folder.
def candidate_library(skill, esc_dir, base=SKILLS_PATH):
    dest = Path(esc_dir) / "library"
    # a revision starts from a clean copy, so a renamed skill of the first try doesn't stay in it
    if dest.exists():
        shutil.rmtree(dest)
    dest.mkdir(parents=True)
    for path in Path(base).glob("*.md"):
        shutil.copy2(path, dest / path.name)
    save_skill(skill, folder=dest)   # an update overwrites the copied file of the same name
    return dest
