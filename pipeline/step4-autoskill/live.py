# Step 4, live mode from a terminal: starts or stops the watcher inside an already open Slicer, the way the
# benchmark runner sends tasks (POST to the Slicer WebServer's /slicer/exec; Slicer's Web Server module
# must be running with exec on). Plain Python: python pipeline/step4-autoskill/live.py start|stop
import argparse
import sys
from pathlib import Path
import requests

STEP4_DIR = Path(__file__).resolve().parent
SLICER_URL = "http://localhost:2016"   # the runner's default

# runs inside Slicer. A stopped watcher is imported fresh first, together with every pipeline/ module it
# imports (ledger, detector, ...): reloading only watcher kept their old code until Slicer restarted
START = """
import sys
if {step4!r} not in sys.path:
    sys.path.insert(0, {step4!r})
import watcher
was_running = watcher.WATCHER is not None
if not was_running:
    for name, module in list(sys.modules.items()):
        if (getattr(module, "__file__", None) or "").startswith({pipeline!r}):
            del sys.modules[name]
    import watcher
watcher.start()
__execResult = {{"was_running": was_running, "running": watcher.WATCHER is not None,
                "status": watcher.WATCHER.status_label.text if watcher.WATCHER else ""}}
"""
STOP = """
import sys
if {step4!r} not in sys.path:
    sys.path.insert(0, {step4!r})
import watcher
was_running = watcher.WATCHER is not None
watcher.stop()
__execResult = {{"was_running": was_running, "running": watcher.WATCHER is not None}}
"""


# sends one piece of code to Slicer and returns its __execResult; exits with a message if Slicer can't be reached
def run_in_slicer(slicer_url, code):
    try:
        response = requests.post(f"{slicer_url}/slicer/exec", data=code, timeout=60)
        response.raise_for_status()
    except requests.RequestException as e:
        sys.exit(f"no Slicer answered at {slicer_url} ({e}).\n"
                 "Open Slicer, start its Web Server module with the Slicer API and exec enabled, or pass --slicer_url.")
    result = response.json()
    if result.get("success") is False:   # the WebServer's answer when the code raised
        sys.exit(f"Slicer reported an error: {result.get('message')}")
    return result


if __name__ == "__main__":
    p = argparse.ArgumentParser(description="Start or stop the Step 4 live-mode watcher in an open Slicer")
    p.add_argument("command", choices=["start", "stop"])
    p.add_argument("--slicer_url", default=SLICER_URL, help="address of the Slicer WebServer (default: %(default)s)")
    args = p.parse_args()
    template = START if args.command == "start" else STOP
    result = run_in_slicer(args.slicer_url, template.format(step4=str(STEP4_DIR), pipeline=str(STEP4_DIR.parent)))
    if args.command == "start":
        if not result.get("running"):
            print("the watcher didn't start; see Slicer's Python console")
        else:
            print(("watcher was already running" if result.get("was_running") else "watcher started")
                  + (f": {result['status']}" if result.get("status") else ""))
    elif not result.get("was_running"):
        print("the watcher wasn't running")
    else:
        print("watcher stopped" if not result.get("running") else "the watcher is still running")
