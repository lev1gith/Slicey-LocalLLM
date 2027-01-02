# Step 4: escalates one failed request in benchmark mode (escalate): local "before" runs, the frontier model's
# redo without skills, a new or updated skill from both chats, then "after" runs of the local model with a
# candidate library; and in live mode (escalate_live), where the frontier model already redid the request
# in the user's Slicer. Records every step in the ledger. Calls Claude (claude -p) and runs the benchmark.
import json
import shutil
import subprocess
import sys
import time
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent.parent))   # pipeline/, for build and refine_round
from build import (ROOT, RESULTS_DIR, PROMPTS_DIR, REWRITE_TEMPLATE, MAX_ROUNDS, trim_chat, call_claude,
                   keep_draft_identity, lint_feedback, parse_skills, TEST_FILES)
from refine_round import find_runs
from refine import parse_actions, lint_changes, rewrite_feedback
from metrics import load_run, split_infra
from library import load_library, render, save_skill, SKILLS_PATH
from retrieve import select_skills
from ledger import update, LEDGER_FILE
from judge import judge, no_verdict

FRONTIER_MODEL = "Opus 5.5"   # the name in Slicey's model list
REPEATS = 3                   # local runs before and after the skill
PASS_NEEDED = 2               # passes out of REPEATS that count as solved
MAX_TRIES = 2                 # the first skill and one revision
# live mode's time limit per background run: twice the local model's own turn in the user's chat, within these
# bounds (seconds), so a long multi-step request isn't cut off at the benchmark's 150 s
LIVE_TIMEOUT_S = (150, 600)
# how the local runs get the skills when nothing else is chosen: skills/library is too long for "full"
SKILLS_MODE, SKILLS_BUDGET = "hybrid", 12000
# characters of whole skills the skill writer sees, best matches first (about 17,000 tokens); the other
# skills are only listed. A library this small is shown in whole
WRITER_SKILLS_CHARS = 60000
# stands between the earlier chat and the request in a live request from the middle of a chat
CONTINUES = "[The conversation continues:]\n"


# runs one task with the benchmark runner and moves the new run folder into dest; returns its path.
# task_args: ["--tasks", id] (a task of tasks/task_prompts.md) or ["--file", path] (live mode's one-task file).
# skills: a library folder, or None for no skills. slicer_url: the Slicer to run in (None: the runner's default).
# The runner's output goes line by line to progress: printed in benchmark mode, the status line in live mode
# timeout: seconds per attempt, None for the runner's default
def run_task(model, task_args, repeats, skills, dest, slicer_url=None, progress=print,
             skills_mode="full", skills_budget=None, timeout=None):
    # -u: unbuffered, or the lines would only arrive when the runner ends
    command = [sys.executable, "-u", "runner/run_benchmark.py", "--model", model, *task_args,
               "--repeats", str(repeats)]
    if skills:
        command += ["--skills", str(skills)]
        if skills_mode != "full":   # full is the runner's default; benchmark commands stay as they were
            command += ["--skills_mode", skills_mode]
        if skills_budget:
            command += ["--skills_budget", str(skills_budget)]
    if slicer_url:
        command += ["--slicer_url", slicer_url]
    if timeout:
        command += ["--timeout", str(timeout)]
    start = time.time()
    try:
        with subprocess.Popen(command, cwd=ROOT, stdout=subprocess.PIPE, stderr=subprocess.STDOUT,
                              text=True) as proc:
            for line in proc.stdout:
                progress(line.rstrip())
        if proc.returncode != 0:
            raise subprocess.CalledProcessError(proc.returncode, command)
    except (subprocess.CalledProcessError, FileNotFoundError):
        raise SystemExit(f"benchmark failed for {model} on {' '.join(task_args)}")

    # the runner writes to the top of results/: take its newest folder for this model,
    # only if it changed after start (so an older run is never moved by mistake)
    new = find_runs(RESULTS_DIR, [model]).get(model)
    if new is None or (RESULTS_DIR / new).stat().st_mtime < start:
        raise SystemExit(f"couldn't find the new run folder for {model} in {RESULTS_DIR}")

    dest = Path(dest)
    dest.mkdir(parents=True, exist_ok=True)
    return Path(shutil.move(str(RESULTS_DIR / new), str(dest / Path(new).name)))


# (passes, attempts) of judged records; attempts without a verdict aren't counted
def passes(records):
    verdicts = [r["passed"] for r in records if r["passed"] is not None]
    return (sum(verdicts), len(verdicts))


# True when the attempts without a verdict (infra errors, e.g. a Slicer crash) could still change
# the PASS_NEEDED-of-REPEATS result, so the runs can't decide anything
def undecided(result):
    passed, judged = result
    return passed < PASS_NEEDED and passed + (REPEATS - judged) >= PASS_NEEDED


# the shortened chat of the run's first attempt that passed or failed
# for the skill prompt, None if run has no such attempt or its chat log is missing
def pick_chat(run_dir, records, passed):
    run_dir = Path(run_dir)   # also accepts a string path
    for record in records:
        if record.get("passed") is passed and record.get("chat_log"):
            log = run_dir / record["chat_log"]
            if not log.exists():
                continue   # e.g. a crashed attempt: try the next one
            return trim_chat(log.read_text(encoding="utf-8"))
    return None


# a run's records with the judge's verdict in "passed" (the check's result moves to "checks_passed"),
# also saved to judge.jsonl. Infra errors are left out; an attempt that didn't finish fails without a Claude call
def judge_run(run_dir, request):
    run_dir = Path(run_dir)
    records, _ = split_infra(load_run(run_dir))
    request = request.replace("{TEST_FILES}", str(TEST_FILES))   # the scene text has real paths
    for record in records:
        if record["outcome"] != "finished":
            verdict = {"passed": False, "reason": record["outcome"]}
        elif not record.get("scene_text"):
            verdict = no_verdict("no scene text was saved for this attempt")
        else:
            text = (run_dir / record["scene_text"]).read_text(encoding="utf-8")
            verdict = judge(request, text)
        record["checks_passed"] = record.get("passed")
        record["passed"] = verdict["passed"]
        record["judge"] = verdict
    lines = [json.dumps(record, ensure_ascii=False) for record in records]
    (run_dir / "judge.jsonl").write_text("\n".join(lines) + "\n", encoding="utf-8")
    return records


# the library for the skill writer: (the skills it sees in whole, the text for the prompt). It can only
# update a skill it sees in whole; the others are listed, so it doesn't add a second one for the same thing
def writer_skills(library, request):
    request = request.split(CONTINUES)[-1].replace(str(TEST_FILES), "{TEST_FILES}")
    shown = select_skills(library, request, WRITER_SKILLS_CHARS, max_rank=None)
    rest = [f"- {name}: {skill['description']}" for name, skill in library.items() if name not in shown]
    text = render(shown)
    if rest:
        text += "\n\n## Other skills, only listed (they can't be updated)\n" + "\n".join(rest)
    return shown, text


# one new or updated skill from the failed local chat and the frontier's chat: draft, generalization
# rewrite, lint, with a redraft if lint rejects it. Returns the skill unsaved, or None.
# revision: what went wrong in the "after" runs of the previous try, for the second try.
# Claude names the category of a new skill, from the existing ones or a new one.
# attempt: 1 for the first skill, 2 for the revision; it's in the file names, so a revision keeps the first try's files
def write_skill(request, local_chat, frontier_chat, esc_id, build_dir, revision="", attempt=1):
    build_dir = Path(build_dir)
    build_dir.mkdir(parents=True, exist_ok=True)
    library = load_library()
    shown_skills, skills_text = writer_skills(library, request)
    categories = ", ".join(sorted({skill["category"] for skill in library.values()}))
    base = ((PROMPTS_DIR / "escalate_skill.md").read_text(encoding="utf-8")
            .replace("{CATEGORIES}", categories)
            .replace("{REQUEST}", request)
            .replace("{LOCAL_CHAT}", local_chat)
            .replace("{FRONTIER_CHAT}", frontier_chat)
            .replace("{REVISION_FEEDBACK}", revision)
            .replace("{EXISTING_SKILLS}", skills_text)
            .replace("{ESCALATION_ID}", esc_id))
    rewrite_template = REWRITE_TEMPLATE.read_text(encoding="utf-8")

    feedback = ""
    failed = []
    for round_no in range(1, MAX_ROUNDS + 1):
        label = f"{esc_id}_t{attempt}_r{round_no}"
        prompt = base.replace("{LINT_FEEDBACK}", feedback)
        changes = parse_actions(call_claude(build_dir, f"{label}_skill", prompt), None, shown_skills)
        # the prompt asks for exactly one change; keep the first add/update if it sent more
        edits = [c for c in changes if c["action"] != "remove"][:1]
        if not edits:
            print(f"   round {round_no}: no usable add/update in the reply")
            return None

        shown = [{k: e[k] for k in ("name", "category", "sources", "description", "body")} for e in edits]
        rewrite_prompt = (rewrite_template
                          .replace("{LINT_FEEDBACK}", rewrite_feedback(failed) if round_no > 1 else "")
                          .replace("{SKILLS}", json.dumps(shown, indent=2, ensure_ascii=False)))
        rewritten = parse_skills(call_claude(build_dir, f"{label}_rewrite", rewrite_prompt), edits[0]["category"])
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


# the library the "after" runs use: a copy of base plus the new or updated skill, in esc_dir/library<attempt>
# (library1, library2), so the revision doesn't overwrite the first try's library.
# skills/library itself is never changed here. Returns the folder.
def candidate_library(skill, esc_dir, base=SKILLS_PATH, attempt=1):
    dest = Path(esc_dir) / f"library{attempt}"
    # always a clean copy of base, so a renamed skill of an earlier try can't stay in it
    if dest.exists():
        shutil.rmtree(dest)
    dest.mkdir(parents=True)
    for path in Path(base).glob("*.md"):
        shutil.copy2(path, dest / path.name)
    save_skill(skill, folder=dest)   # an update overwrites the copied file of the same name
    return dest


# the {REVISION_FEEDBACK} section of the second try: the skill that didn't help, its score, the judge's
# reason for each failed attempt and a failed chat (the skill isn't in {EXISTING_SKILLS}, which shows
# skills/library)
def revision_feedback(skill, after, failed_chat, reasons):
    parts = [
        "## A previous try didn't help",
        "",
        f"Your skill below was added to the library, but the small model still passed only {after[0]} "
        f"of {after[1]} attempts. Write a better version that fixes what it was still missing; "
        "you may keep its name.",
        f"\n### {skill['name']}\n{skill['description']}\n\n{skill['body']}",
    ]
    if reasons:
        parts.append("\nWhat was wrong with the result in each failed attempt:\n\n"
                     + "\n".join(f"- {reason}" for reason in reasons))
    if failed_chat:
        parts.append(f"\nA failed attempt of the small model with this skill:\n\n{failed_chat}")
    return "\n".join(parts)


# the part benchmark and live mode share: write a skill from the failed local chat and the frontier's chat,
# try it in after runs, revise it once if needed. run(skills, dest) does the local runs in that mode's way;
# finish(**fields) writes the outcome to the ledger and returns the entry. An accepted skill goes into skills/library
def skill_loop(request, local_chat, frontier_chat, esc_id, esc_dir, run, finish, progress=print):
    revision, tries = "", []
    for attempt in range(1, MAX_TRIES + 1):
        progress(f"{esc_id}: writing a skill (try {attempt})")
        skill = write_skill(request, local_chat, frontier_chat, esc_id, esc_dir, revision, attempt=attempt)
        if skill is None:
            return finish(outcome="skill_rejected", tries=tries)
        library = candidate_library(skill, esc_dir, attempt=attempt)
        progress(f"{esc_id}: testing the local model with the skill {skill['name']} ({REPEATS} tries)")
        after = run(library, esc_dir / f"after{attempt}")
        after_records = judge_run(after, request)
        after_passes = passes(after_records)
        progress(f"{esc_id}: the local model passed {after_passes[0]} of {after_passes[1]} tries with the skill")
        tries.append({"skill": skill["name"], "action": skill["action"], "after": after_passes})
        if undecided(after_passes):   # too many attempts lost: not the model's fault
            return finish(outcome="infra", tries=tries)
        if after_passes[0] >= PASS_NEEDED:
            (esc_dir / "skill.json").write_text(json.dumps(skill, indent=2, ensure_ascii=False),
                                                 encoding="utf-8")
            save_skill(skill)
            return finish(outcome="accepted", verified=True, skill=skill["name"],
                          action=skill["action"], tries=tries)
        reasons = [r["judge"]["reason"] for r in after_records if r["passed"] is False]
        revision = revision_feedback(skill, after_passes, pick_chat(after, after_records, False), reasons)
    # verified=False only here: the model had a skill and still failed, which counts
    # towards failed_verifications; the other stops aren't the model's fault
    return finish(outcome="not_verified", verified=False, tries=tries)


# escalates one ledger entry the detector marked "escalate" (needs id, model, task_id, request):
# before runs -> frontier redo -> skill -> after runs, with one revision. The local runs get the skills in the
# entry's skills_mode and skills_budget. Writes the outcome to the ledger and returns the entry. An accepted skill is saved into skills/library.
def escalate(entry, ledger_file=LEDGER_FILE):
    esc_id, model, task_id = entry["id"], entry["model"], entry["task_id"]
    esc_dir = RESULTS_DIR / "part4" / esc_id

    def finish(**fields):
        return update(esc_id, fields, ledger_file)

    def run(skills, dest):
        return run_task(model, ["--tasks", task_id], REPEATS, skills, dest,
                        skills_mode=entry["skills_mode"], skills_budget=entry["skills_budget"])

    try:
        before = run(SKILLS_PATH, esc_dir / "before")
        before_records = judge_run(before, entry["request"])
        before_passes = passes(before_records)
        if undecided(before_passes):
            return finish(outcome="infra", before=before_passes)
        if before_passes[0] >= PASS_NEEDED:
            return finish(outcome="not_needed", before=before_passes)

        # marked before the call: a frontier run that crashes still counts against the daily budget
        update(esc_id, {"frontier_called": True, "before": before_passes}, ledger_file)
        frontier = run_task(FRONTIER_MODEL, ["--tasks", task_id], 1, None, esc_dir / "frontier")
        frontier_records = judge_run(frontier, entry["request"])
        frontier_passes = passes(frontier_records)
        if frontier_passes[1] == 0:   # no verdict, e.g. the judge call failed
            return finish(outcome="infra")
        if frontier_passes[0] < 1:
            return finish(outcome="frontier_failed")

        local_chat = pick_chat(before, before_records, False)
        frontier_chat = pick_chat(frontier, frontier_records, True)
        if local_chat is None or frontier_chat is None:
            return finish(outcome="no_chat")

        return skill_loop(entry["request"], local_chat, frontier_chat, esc_id, esc_dir, run, finish)
    except SystemExit as error:   # run_task: the benchmark failed or its run folder wasn't found
        return finish(outcome="error", error=str(error))


# live mode: escalates the job the watcher wrote after the frontier model redid a request in the user's
# Slicer (job_file: results/part4/live/esc-NNNN/job.json). Unlike benchmark mode, the frontier model already
# ran, so its result is judged first, and the local runs start from the user's scene before the request
# (the job's snapshot) in the background Slicer at slicer_url. Then the same before runs and skill loop.
# before_run() is called before each batch of local runs: the job process waits there while the user is
# busy, so its runs and the user's requests don't share LM Studio (the Claude steps go on meanwhile).
# A request in the middle of a chat ("now the left one") gets the earlier chat in front, in Slicey's own
# format for a new session, for the local runs, the judge and the skill writer; skills are still picked
# by the request alone (skills_query), as the watcher does
def escalate_live(job_file, slicer_url, progress=print, ledger_file=LEDGER_FILE, before_run=None):
    job_file = Path(job_file)
    job = json.loads(job_file.read_text(encoding="utf-8"))
    esc_id, model, request = job["id"], job["model"], job["request"]
    esc_dir = job_file.parent
    query = request
    if job.get("earlier_chat"):
        earlier = (ROOT / job["earlier_chat"]).read_text(encoding="utf-8")
        request = (f"[Earlier part of this conversation (Slicey chat transcript):]\n{earlier}\n\n"
                   f"{CONTINUES}{request}")

    def finish(**fields):
        return update(esc_id, fields, ledger_file)

    # the task id "live" has no dash: the runner reads "a-b" as a range of task ids
    task_file = esc_dir / "task.json"
    task_file.write_text(json.dumps([{"id": "live", "prompt": request, "skills_query": query,
                                      "start_scene": str(ROOT / job["snapshot"])}], ensure_ascii=False),
                         encoding="utf-8")

    # the runs use the user's skills mode; "off" runs with the default mode, since a skill check without
    # skills can't tell whether the skill helps
    mode, budget = job.get("skills_mode", "full"), job.get("skills_budget")
    if mode == "off":
        mode, budget = SKILLS_MODE, SKILLS_BUDGET
    low, high = LIVE_TIMEOUT_S
    # an older job without the turn's time gets the runner's default
    timeout = min(high, max(low, round(2 * job["local_wall_s"]))) if job.get("local_wall_s") else None

    def run(skills, dest):
        if before_run:
            before_run()
        return run_task(model, ["--file", str(task_file)], REPEATS, skills, dest, slicer_url, progress,
                        mode, budget if mode in ("bm25", "hybrid") else None, timeout=timeout)

    try:
        progress(f"{esc_id}: checking the frontier model's result")
        verdict = judge(request, (ROOT / job["frontier_scene"]).read_text(encoding="utf-8"))
        if verdict["passed"] is None:   # e.g. the judge call failed
            return finish(outcome="infra", frontier_judge=verdict)
        if not verdict["passed"]:
            return finish(outcome="frontier_failed", frontier_judge=verdict)

        progress(f"{esc_id}: testing the local model without a new skill ({REPEATS} tries)")
        before = run(SKILLS_PATH, esc_dir / "before")
        before_records = judge_run(before, request)
        before_passes = passes(before_records)
        progress(f"{esc_id}: the local model passed {before_passes[0]} of {before_passes[1]} tries without a new skill")
        if undecided(before_passes):
            return finish(outcome="infra", before=before_passes)
        if before_passes[0] >= PASS_NEEDED:
            return finish(outcome="not_needed", before=before_passes)
        update(esc_id, {"before": before_passes}, ledger_file)

        # a failed before run, as in benchmark mode; the user's own attempt if none has a chat log
        local_chat = (pick_chat(before, before_records, False)
                      or trim_chat((ROOT / job["local_chat"]).read_text(encoding="utf-8")))
        frontier_chat = trim_chat((ROOT / job["frontier_chat"]).read_text(encoding="utf-8"))
        return skill_loop(request, local_chat, frontier_chat, esc_id, esc_dir, run, finish, progress)
    except SystemExit as error:   # run_task: the benchmark failed or its run folder wasn't found
        return finish(outcome="error", error=str(error))
