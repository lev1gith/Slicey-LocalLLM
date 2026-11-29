from pathlib import Path
import json
import re
from lint import lint_skill, load_prompts
from library import load_library, render, save_skill, SKILLS_PATH
from llm import ask
from failure_summary import SUMMARY_FILE
from datetime import datetime



ROOT = Path(__file__).resolve().parent.parent
RESULTS_DIR = ROOT / "results"
TEST_FILES = ROOT / "checks" / "test_files"
DRAFT_TEMPLATE = ROOT / "skills" / "prompts" / "draft_skills.md"
DRY_RUN_DIR = RESULTS_DIR / "build_dry_run"   # --dry-run writes the filled prompts here
BUILD_DIR = RESULTS_DIR / "build"

# the template's placeholders filled in with str.replace, not str.format:
# the evidence ({TEST_FILES}) and the template's JSON example contain other braces
def fill_template(template, category, evidence, existing):
    return (template
            .replace("{CATEGORY}", category)
            .replace("{EXISTING_SKILLS}", existing)
            .replace("{EVIDENCE}", evidence))

def main(summary_files, reference_file, categories=None, dry_run=False):
    summaries = [load_json(f) for f in summary_files]
    reference = load_json(reference_file)
    groups = group_failures(summaries)
    prompts = {t["id"]: t["prompt"] for t in load_prompts()}
    template = DRAFT_TEMPLATE.read_text(encoding="utf-8")

    # one folder per build: the prompt and Claude's raw reply for every category
    if not dry_run:
        build_dir = BUILD_DIR / datetime.now().strftime("%Y-%m-%dT%H-%M-%S")
        build_dir.mkdir(parents=True, exist_ok=True)
        print(f"Build -> {build_dir}")

    for category, tasks in sorted(groups.items()):
        if categories and category not in categories:
            continue
        # rendered per category, so each call sees the skills saved by the categories before it
        existing = render(load_library()) or "(none yet)"
        evidence = build_evidence(tasks, prompts, reference, reference_file.parent)
        prompt = fill_template(template, category, evidence, existing)
        print(f"== {category}: tasks {', '.join(sorted(tasks))}, prompt {len(prompt)} chars")

        if dry_run:
            DRY_RUN_DIR.mkdir(parents=True, exist_ok=True)
            out = DRY_RUN_DIR / f"{category}.md"
            out.write_text(prompt, encoding="utf-8")
            print(f"   -> {out}")
        else:
            # prompt saved before the call, reply right after it: nothing is lost if parsing fails
            (build_dir / f"{category}_prompt.md").write_text(prompt, encoding="utf-8")
            reply = ask(prompt)
            reply_file = build_dir / f"{category}_reply.txt"
            reply_file.write_text(reply, encoding="utf-8")

            skills = parse_skills(reply, category)
            saved, rejected = lint_and_save(skills, build_dir)
            print(f"   {len(skills)} proposed, {len(saved)} saved, {len(rejected)} rejected")



REQUIRED = ("name", "description", "sources", "body")
NAME_OK = re.compile(r"^[a-z0-9_]+$")   # snake_case, safe as a file name

# Claude's reply (a JSON list) -> skill dicts with the fields save_skill needs;
# anything malformed is skipped with a message instead of crashing the build
def parse_skills(reply, category):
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

    skills = []
    for i, item in enumerate(items):
        if not isinstance(item, dict):
            print(f"   skipped item {i}: not an object")
            continue
        missing = [key for key in REQUIRED if not item.get(key)]
        if missing:
            print(f"   skipped item {i}: missing {', '.join(missing)}")
            continue
        name = str(item["name"]).strip()
        if not NAME_OK.match(name):
            print(f"   skipped item {i}: name {name!r} is not snake_case")
            continue
        sources = item["sources"]
        if not isinstance(sources, list):
            sources = [sources]
        skills.append({
            "name": name,
            "description": " ".join(str(item["description"]).split()),  # one line, for the header
            "category": category,                                       # set here, not trusted from the reply
            "sources": [str(s).strip() for s in sources],
            "body": str(item["body"]).strip(),
        })
    return skills

# lint each skill: save the ones that pass to the library, and write the others
# (with their problems) to build_dir/rejected/ so they can be read later
def lint_and_save(skills, build_dir):
    saved, rejected = [], []
    for skill in skills:
        problems = lint_skill(skill)
        if (SKILLS_PATH / f"{skill['name']}.md").exists():
            problems.append("a skill with this name already exists in the library")

        if problems:
            rejected_dir = build_dir / "rejected"
            rejected_dir.mkdir(parents=True, exist_ok=True)
            data = {"skill": skill, "problems": problems}
            (rejected_dir / f"{skill['name']}.json").write_text(
                json.dumps(data, indent=2, ensure_ascii=False), encoding="utf-8")
            print(f"   rejected {skill['name']}:")
            for problem in problems:
                print(f"      {problem}")
            rejected.append(skill["name"])
        else:
            path = save_skill(skill)
            print(f"   saved {skill['name']} -> {path.relative_to(ROOT)}")
            saved.append(skill["name"])
    return saved, rejected


def load_json(path):
    return json.loads(path.read_text(encoding="utf-8"))

def group_failures(summaries):
    groups = {}
    for summary in summaries:
        model = summary["model"]
        for entry in summary["failing"]:
            category = entry["category"]
            task_id = entry["task_id"]
            for attempt in entry["attempts_detail"]:
                groups.setdefault(category, {}).setdefault(task_id, []).append((model, attempt))
    return groups

# one tool call and its result, as Slicey writes them in the chat log:
# ### Tool call: <name> / ```json <args> ``` / **Result of <name>:** / ```json <result> ```
TOOL_BLOCK = re.compile(
    r"### Tool call: (\w+)\n\n```json\n(.*?)\n```\n\n"
    r"\*\*Result of \w+:\*\*\n\n```json\n(.*?)\n```",
    re.S,
)
MAX_CODE = 1500     # chars of code kept per tool call
MAX_RESULT = 300    # chars of a successful result kept per tool call

# a tool result cut down to what explains the next step:
# the error's last line ("AttributeError: ..."), or the start of the output
def short_result(result_json):
    try:
        result = json.loads(result_json)
    except ValueError:
        return shorten(result_json, MAX_RESULT)
    if not isinstance(result, dict):
        return shorten(str(result), MAX_RESULT)

    error = result.get("error")
    if error:
        lines = [line for line in str(error).splitlines() if line.strip()]
        return "ERROR: " + (lines[-1].strip() if lines else "")

    # successful python call: what it printed (or returned); other tools: the whole result
    if "stdout" in result:
        output = (result.get("stdout") or "") + (result.get("stderr") or "")
        if not output.strip() and result.get("result") is not None:
            output = json.dumps(result["result"])
        return "OK: " + shorten(output.strip(), MAX_RESULT) if output.strip() else "OK"
    return "OK: " + shorten(json.dumps(result), MAX_RESULT)

def shorten(text, limit):
    return text if len(text) <= limit else text[:limit] + f" [... {len(text) - limit} more chars]"

# a chat log cut down for the builder prompt: the model's own text, the code it ran,
# and one line per result. The task prompt is left out (build_evidence adds it once).
def trim_chat(text, max_chars=4000):
    # drop the title line and the "## You" prompt: start at the model's first move
    starts = [i for i in (text.find("\n### Tool call:"), text.find("\n## Slicey")) if i != -1]
    body = text[min(starts):] if starts else ""

    def replace(m):
        name, args_json, result_json = m.groups()
        try:
            args = json.loads(args_json)
        except ValueError:
            args = {}
        if not isinstance(args, dict):
            args = {}
        if "code" in args:
            call = f"```python\n{shorten(str(args['code']), MAX_CODE)}\n```"
        else:
            # file tools: the path is what matters, not the file content written
            shown = {k: v for k, v in args.items() if k != "content"}
            call = json.dumps(shown, ensure_ascii=False)
        return f"[{name}] {call}\n-> {short_result(result_json)}"

    body = TOOL_BLOCK.sub(replace, body)
    body = re.sub(r"\n{3,}", "\n\n", body).strip()
    # the same placeholder the task prompts use, instead of this machine's absolute path
    body = body.replace(str(TEST_FILES), "{TEST_FILES}")
    # the chat's own "## Slicey" headings would clash with the evidence's "## Task" headings
    body = re.sub(r"^## Slicey\n+", "(model) ", body, flags=re.M)

    # still too long: keep the first approach and where it ended up
    if len(body) > max_chars:
        half = max_chars // 2
        body = body[:half] + "\n\n[... middle of the chat trimmed ...]\n\n" + body[-half:]
    return body


# one category's evidence for the builder: per task, the prompt, each local model's
# trimmed failed chat (with its first check failure), and the reference model's
# trimmed chat if it passed the task
def build_evidence(tasks, prompts, reference, reference_dir):
    parts = []
    for task_id in sorted(tasks):
        parts.append(f"## Task {task_id}\nPrompt: {prompts[task_id]}")

        for model, attempt in tasks[task_id]:
            failures = attempt["failures"]
            first = failures[0] if failures else "no check failure recorded"
            header = f"### {model}: {attempt['outcome']}, first failure: {first}"
            log = attempt.get("chat_log")
            if log and Path(log).exists():
                chat = trim_chat(Path(log).read_text(encoding="utf-8", errors="replace"))
            else:
                chat = "(no chat log)"
            parts.append(f"{header}\n{chat}")

        if task_id in reference["passed"]:
            ref_log = reference_dir / "outputs" / f"task{task_id}_rep1_chat.md"
            if ref_log.exists():
                chat = trim_chat(ref_log.read_text(encoding="utf-8", errors="replace"))
                parts.append(f"### Reference ({reference['model']}, passed)\n{chat}")
    return "\n\n".join(parts)


if __name__ == "__main__":
    import argparse
    p = argparse.ArgumentParser(description="Write skills from the failing train tasks of one or more runs")
    p.add_argument("--run_ids", nargs="+", required=True,
                   help="one or more run folder names in results/, e.g. qwen3-5-4b_2026-11-26T23-28-28")
    p.add_argument("--reference_run", required=True,
                   help="run of the frontier model (e.g. Opus) whose passed chats are shown as examples")
    p.add_argument("--categories", nargs="+",
                   choices=["load", "segment", "measure", "view", "export"],
                   help="only build these categories (default: all)")
    p.add_argument("--dry_run", action="store_true",
                   help=f"don't call Claude, write the filled prompts to {DRY_RUN_DIR.relative_to(ROOT)}/")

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

    main(summary_files, reference_file, categories=args.categories, dry_run=args.dry_run)
