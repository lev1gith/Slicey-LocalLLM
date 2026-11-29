from pathlib import Path
import json
import re


RESULTS_DIR = Path(__file__).resolve().parent.parent / "results"
TEST_FILES = Path(__file__).resolve().parent.parent / "checks" / "test_files"

def main(frontier_files, reference_file):
    frontiers = [load_json(f) for f in frontier_files]
    reference = load_json(reference_file)
    groups = group_failures(frontiers)
    print({cat: sorted(tasks) for cat, tasks in sorted(groups.items())})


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

    # still too long: keep the first approach and where it ended up
    if len(body) > max_chars:
        half = max_chars // 2
        body = body[:half] + "\n\n[... middle of the chat trimmed ...]\n\n" + body[-half:]
    return body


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
