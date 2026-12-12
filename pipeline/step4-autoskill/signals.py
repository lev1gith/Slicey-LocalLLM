# turns one attempt(chat log + record) into a dict of numbers, needed for the error detector
import json
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent.parent))   # pipeline/, for build.py
from build import TOOL_BLOCK

# error text patterns per kind: syntax = the model's own weakness, unknown_api = probably a missing skill,
# file = wrong path or wrong file tool
SYNTAX = ("SyntaxError", "IndentationError")
UNKNOWN_API = ("AttributeError", "NameError", "ModuleNotFoundError", "ImportError")
FILE = ("File does not", "read-only", "not inside any shared folder", "Is a directory",
        "is not a directory", "FileNotFoundError", "No such file")


# list of tool calls, each {tool, code, success, error}
# success is None when the result couldn't be parsed (Slicey cuts very long results)
def parse_calls(chat_text):
    calls = []
    for call in TOOL_BLOCK.finditer(chat_text):
        name, args_json, result_json = call.groups()
        try:
            arguments = json.loads(args_json)
        except ValueError:
            arguments = {}
        code = arguments.get("code") if isinstance(arguments, dict) else None

        try:
            result = json.loads(result_json)
        except ValueError:
            result = None
        if isinstance(result, dict):
            error = result.get("error")
            # only run_python_in_slicer reports "success"; the file tools only report an error
            success = result["success"] if "success" in result else not error
        else:
            error, success = None, None

        calls.append({"tool": name, "code": code, "success": success, "error": error})
    return calls


# sorts one error into syntax / unknown_api / file / other, checked in that order
# (a traceback can name several errors); None when there was no error
def error_kind(error_text):
    if not error_text:
        return None
    if any(p in error_text for p in SYNTAX):
        return "syntax"
    if any(p in error_text for p in UNKNOWN_API):
        return "unknown_api"
    if any(p in error_text for p in FILE):
        return "file"
    return "other"


# the numbers the detector reads for one attempt; record is its line from results.jsonl.
# passed is left out on purpose: it's the label the detector is tested against
def chat_signals(chat_text, record):
    calls = parse_calls(chat_text)
    python_calls = [c for c in calls if c["tool"] == "run_python_in_slicer"]
    failed = [c for c in calls if c["success"] is False]   # None = unreadable result, not a failure

    errors_by_kind = {"syntax": 0, "unknown_api": 0, "file": 0, "other": 0}
    for c in failed:
        errors_by_kind[error_kind(c["error"]) or "other"] += 1   # failed without error text -> other

    streak = max_streak = 0
    for c in calls:
        streak = streak + 1 if c["success"] is False else 0
        max_streak = max(max_streak, streak)

    return {
        "n_calls": len(calls),
        "n_python": len(python_calls),
        "n_errors": len(failed),
        "error_rate": len(failed) / len(calls) if calls else 0.0,
        "max_error_streak": max_streak,
        "errors_by_kind": errors_by_kind,
        "n_lookups": sum("dir(" in (c["code"] or "") for c in python_calls),
        "final_ok": python_calls[-1]["success"] if python_calls else None,
        "timed_out": record["outcome"] == "timeout",
        "wall_s": record.get("wall_s"),
        "output_tokens": (record.get("session_usage") or {}).get("outputTokens"),
    }


# python signals.py <run>/outputs/taskXX_repN_chat.md: prints its calls and its signals
if __name__ == "__main__":
    chat_file = Path(sys.argv[1])
    text = chat_file.read_text(encoding="utf-8")
    for call in parse_calls(text):
        print(call["tool"], call["success"], error_kind(call["error"]),
              (call["error"] or "")[-80:].replace("\n", " "))

    run_dir = chat_file.parent.parent
    with open(run_dir / "results.jsonl", encoding="utf-8") as f:
        records = [json.loads(line) for line in f if line.strip()]
    record = next(r for r in records if (r.get("chat_log") or "").endswith(chat_file.name))
    print(json.dumps(chat_signals(text, record), indent=1))
