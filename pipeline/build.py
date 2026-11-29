from pathlib import Path
import json
import re
from lint import load_prompts
from library import load_library, render


ROOT = Path(__file__).resolve().parent.parent
RESULTS_DIR = ROOT / "results"
TEST_FILES = ROOT / "checks" / "test_files"
DRAFT_TEMPLATE = ROOT / "skills" / "prompts" / "draft_skills.md"
DRY_RUN_DIR = RESULTS_DIR / "build_dry_run"   # --dry-run writes the filled prompts here

# the template's placeholders filled in with str.replace, not str.format:
# the evidence ({TEST_FILES}) and the template's JSON example contain other braces
def fill_template(template, category, evidence, existing):
    return (template
            .replace("{CATEGORY}", category)
            .replace("{EXISTING_SKILLS}", existing)
            .replace("{EVIDENCE}", evidence))

def main(frontier_files, reference_file, categories=None, dry_run=False):
    frontiers = [load_json(f) for f in frontier_files]
    reference = load_json(reference_file)
    groups = group_failures(frontiers)
    prompts = {t["id"]: t["prompt"] for t in load_prompts()}
    template = DRAFT_TEMPLATE.read_text(encoding="utf-8")
    existing = render(load_library()) or "(none yet)"

    for category, tasks in sorted(groups.items()):
        if categories and category not in categories:
            continue
        evidence = build_evidence(tasks, prompts, reference, reference_file.parent)
        prompt = fill_template(template, category, evidence, existing)
        print(f"== {category}: tasks {', '.join(sorted(tasks))}, prompt {len(prompt)} chars")

        if dry_run:
            DRY_RUN_DIR.mkdir(parents=True, exist_ok=True)
            out = DRY_RUN_DIR / f"{category}.md"
            out.write_text(prompt, encoding="utf-8")
            print(f"   -> {out}")
        else:
            raise SystemExit("only --dry-run is implemented so far")


def load_json(path):
    return json.loads(path.read_text(encoding="utf-8"))

def group_failures(frontiers):
    groups = {}
    for frontier in frontiers:
        model = frontier["model"]
        for entry in frontier["failing"]:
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

    frontier_files = []
    for run_id in args.run_ids:
        path = RESULTS_DIR / run_id / "frontier.json"
        if not path.exists():
            p.error(f"no frontier.json in {path.parent}, run frontier.py on it first")
        frontier_files.append(path)

    reference_file = RESULTS_DIR / args.reference_run / "frontier.json"
    if not reference_file.exists():
        p.error(f"no frontier.json in {reference_file.parent}, run frontier.py on it first")

    main(frontier_files, reference_file, categories=args.categories, dry_run=args.dry_run)
