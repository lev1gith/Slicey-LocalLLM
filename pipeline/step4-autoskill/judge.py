# asks Claude whether a request was carried out, from the request and the scene text
# used by escalate.py and later by the watcher
import json
import re
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent.parent))   # pipeline/, for build
from build import PROMPTS_DIR
from llm import ask

# a full id, not the "sonnet" alias: verdicts must not change when Claude Code moves the alias to a newer model
JUDGE_MODEL = "claude-sonnet-5-5"


# Claude's reply as a dict, or None if it isn't the JSON object judge.md asks for
def parse_reply(reply):
    text = reply.strip()
    text = re.sub(r"^```(?:json)?\s*\n", "", text)   # fences, in case Claude added them anyway
    text = re.sub(r"\n```\s*$", "", text)
    try:
        data = json.loads(text)
    except ValueError:
        return None
    if not isinstance(data, dict):
        return None
    checkpoints = data.get("checkpoints") or []
    if not isinstance(checkpoints, list) or not all(isinstance(c, dict) for c in checkpoints):
        return None
    return data


# returns: a failed checkpoint fails the whole task and can't tell(by judge) gives None + error
def final_verdict(judge_reply_verdict):
    checkpoints = judge_reply_verdict.get("checkpoints") or []
    verdicts = [judge_reply_verdict.get("passed")] + [c.get("passed") for c in checkpoints]
    if any(v is False for v in verdicts):
        passed = False
    elif all(v is True for v in verdicts):
        passed = True
    else:
        passed = None

    result = {"passed": passed, "reason": judge_reply_verdict.get("reason", ""),
             "checkpoints": checkpoints}

    if passed is None:
        result["error"] = f"the judge couldn't tell: {result['reason']}"
    return result


# the full prompt for judge, judge.md with the request, the scene text and any checkpoints filled in
# the scene goes in last, because it can contain any text
def build_prompt(request, scene_text, checkpoints=()):
    judge_file = Path(PROMPTS_DIR / "judge.md").read_text(encoding="utf-8")
    section = ""
    if checkpoints:
        numbered = [f"{i}. {text}" for i, text in enumerate(checkpoints, 1)]
        section = "\n# Checkpoints\n\n" + "\n".join(numbered) + "\n"

    return (judge_file.replace("{REQUEST}", request)
                      .replace("{CHECKPOINTS}", section)
                      .replace("{SCENE}", scene_text))


# a result without a verdict never counts as a pass
def no_verdict(error):
    return {"passed": None, "reason": "", "checkpoints": [], "error": error}


# ask claude whether the scene shows that the request was carried out
def judge(request, scene_text, checkpoints=(), model=JUDGE_MODEL):
    try:
        reply = ask(build_prompt(request, scene_text, checkpoints), model=model)
    except RuntimeError as e:
        return no_verdict(str(e))

    data = parse_reply(reply)
    if data is None:
        return no_verdict(f"The judge's reply isn't valid JSON: {reply[:200]!r}")

    answered = len(data.get("checkpoints") or [])
    if answered != len(checkpoints):
        return no_verdict(f"the judge answered {answered} of {len(checkpoints)}")

    return final_verdict(data)
