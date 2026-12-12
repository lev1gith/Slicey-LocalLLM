# turns one attempt(chat log + record) into a dict of numbers, needed for the error detector
import json
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent.parent))   # pipeline/, for build.py
from build import TOOL_BLOCK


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




if __name__ == "__main__":
    text = Path(sys.argv[1]).read_text(encoding="utf-8")
    for call in parse_calls(text):
        print(call["tool"], call["success"], (call["error"] or "")[-80:].replace("\n", " "))
