# Step 4, live mode: the job process. The watcher (in the user's Slicer) starts it with Slicer's Python and
# sends it escalation jobs; it runs them one at a time with escalate_live, using a hidden background Slicer
# (background_slicer.py) for the local model's runs, so the user's Slicer stays free.
# Talks to the watcher only through stdin/stdout, one JSON object per line:
#   in:  {"cmd": "job", "path": ".../esc-0017/job.json"}, {"cmd": "pause"}, {"cmd": "go"}, {"cmd": "stop"}
#   out: {"progress": "..."}, {"done": "esc-0017", "outcome": "...", "skill": ...}, {"error": "..."}
# Start values come in the LIVE_CONFIG environment variable (JSON): launcher, slicey_dir, server_url, models, effort.
import json
import os
import queue
import socket
import subprocess
import sys
import threading
import time
import traceback
from pathlib import Path
import requests

STEP4_DIR = Path(__file__).resolve().parent
sys.path.insert(0, str(STEP4_DIR.parent))   # pipeline/: build, library, retrieve
sys.path.insert(0, str(STEP4_DIR))          # step4-autoskill/: escalate, ledger
from build import RESULTS_DIR
from escalate import escalate_live, REPEATS
from ledger import update

# stdout carries the messages only: everything else printed (escalate, call_claude) goes to stderr,
# which the watcher keeps as a log
OUT = sys.stdout
sys.stdout = sys.stderr

LIVE_DIR = RESULTS_DIR / "part4" / "live"
STARTUP_SCRIPT = STEP4_DIR / "background_slicer.py"
READY_TIMEOUT_S = 120   # the background Slicer usually answers in 5-10 s


# one message to the watcher (only the main thread sends)
def send(**message):
    OUT.write(json.dumps(message, ensure_ascii=False) + "\n")
    OUT.flush()


# a port nobody listens on now, for the background Slicer's WebServer
def free_port():
    with socket.socket() as s:
        s.bind(("127.0.0.1", 0))
        return s.getsockname()[1]


# the hidden second Slicer: started when the first job needs it, then reused; started again if it died
class Background:
    # config: the watcher's LIVE_CONFIG (launcher, slicey_dir, server_url, models, effort)
    def __init__(self, config):
        self.config = config
        self.proc = None
        self.url = None

    # its WebServer address, after starting it if it isn't running; RuntimeError if it doesn't answer
    def ensure(self):
        if self.proc is not None and self.proc.poll() is None:
            return self.url
        port = free_port()
        bg_config = {"port": port, "parent_pid": os.getpid(), "server_url": self.config["server_url"],
                     "models": self.config["models"], "effort": self.config.get("effort", ""),
                     "chat_dir": str(LIVE_DIR / "background_chats")}
        log = open(LIVE_DIR / "background_slicer.log", "a", encoding="utf-8")
        self.proc = subprocess.Popen(
            [self.config["launcher"], "--disable-settings", "--additional-module-paths", self.config["slicey_dir"],
             "--no-splash", "--python-script", str(STARTUP_SCRIPT)],
            env={**os.environ, "BG_CONFIG": json.dumps(bg_config)}, stdout=log, stderr=subprocess.STDOUT)
        self.url = f"http://127.0.0.1:{port}"
        start = time.time()
        while True:
            try:
                requests.post(f"{self.url}/slicer/exec", data="__execResult = {'ok': 1}", timeout=2).raise_for_status()
                return self.url
            except requests.RequestException:
                if self.proc.poll() is not None or time.time() - start > READY_TIMEOUT_S:
                    raise RuntimeError(f"the background Slicer didn't start (exit code {self.proc.poll()}), "
                                       f"see {LIVE_DIR / 'background_slicer.log'}")
                time.sleep(0.5)

    # asks it to quit through its own WebServer: killing the launcher wouldn't end the real app on Windows
    # and Linux. If this fails, it quits by itself within 2 s once this process is gone
    def stop(self):
        if self.proc is None or self.proc.poll() is not None:
            return
        try:
            requests.post(f"{self.url}/slicer/exec", data="import slicer\nslicer.util.exit(0)", timeout=2)
        except requests.RequestException:
            pass   # it quits before it answers


# reads the watcher's commands until "stop" or the end of stdin (the user's Slicer closed or crashed),
# then quits at once, also in the middle of a job: the job keeps no outcome, so the watcher queues it again
# next time. shortcut: a runner still running then may leave a partial run folder at the top of results/
def read_commands(jobs, gate, background):
    queued = set()
    for line in sys.stdin:
        try:
            command = json.loads(line)
        except ValueError:
            continue   # not a command; the watcher only sends JSON
        name = command.get("cmd")
        if name == "job" and command.get("path") not in queued:   # the same job twice: once is enough
            queued.add(command["path"])
            jobs.put(command["path"])
        elif name == "pause":
            gate.clear()
        elif name == "go":
            gate.set()
        elif name == "stop":
            break
    background.stop()
    os._exit(0)   # not sys.exit: the main thread may be inside a job, which must not finish or write an outcome


# one job: escalate_live with the gate before each batch of local runs, its progress sent as messages.
# Failures are written to the ledger, so a job that keeps failing isn't queued again forever: "infra" if the
# background Slicer didn't start (it doesn't block similar requests later), "error" for anything else
def run_job(job_file, gate, background):
    esc_id = job_file.parent.name

    # short steps for the user's status line; every raw line (the runner's paths, the prompt, warm-up time)
    # only goes to the log. The runner prints "live: <prompt>" when a try starts (escalate_live's task id is
    # "live") and "-> <outcome>: ..." when it ends; the tries are counted per batch of local runs
    batch = {"name": None, "try": 0}

    def progress(line):
        line = line.strip()
        if not line:
            return
        print(line)   # stdout is stderr here: the log
        if line.startswith(f"{esc_id}: "):   # escalate's own steps
            step = line[len(esc_id) + 2:]
            if step.startswith("testing the local model"):
                batch["name"], batch["try"] = step.split(" (")[0], 0
                send(progress=f"{esc_id}: {batch['name']}: starting (the model may need a minute to warm up)")
            else:
                send(progress=line)
        elif batch["name"] and line.startswith("live: "):
            batch["try"] += 1
            send(progress=f"{esc_id}: {batch['name']}, try {batch['try']} of {REPEATS} running")
        elif batch["name"] and line.startswith("-> "):
            send(progress=f"{esc_id}: {batch['name']}, try {batch['try']} of {REPEATS} done "
                          f"({line[3:].split(':')[0]})")

    def before_run():
        if not gate.is_set():
            send(progress=f"{esc_id}: waiting until you've been idle for 2 minutes (no new prompt sent)")
            gate.wait()

    outcome = "infra"
    try:
        url = background.ensure()
        outcome = "error"
        entry = escalate_live(job_file, url, progress, before_run=before_run)
        send(done=esc_id, outcome=entry.get("outcome"), skill=entry.get("skill"))
    except Exception as error:
        traceback.print_exc()   # to stderr, the watcher's live_worker.log
        send(error=f"{esc_id}: {error!r}")
        try:
            update(esc_id, {"outcome": outcome, "error": repr(error)})
        except KeyError:
            pass   # no ledger entry for this job: nothing to mark


# the job loop: the gate starts closed, the watcher opens it once the user has been idle
def main():
    config = json.loads(os.environ["LIVE_CONFIG"])
    LIVE_DIR.mkdir(parents=True, exist_ok=True)
    jobs, gate = queue.Queue(), threading.Event()
    background = Background(config)
    threading.Thread(target=read_commands, args=(jobs, gate, background), daemon=True).start()
    while True:
        run_job(Path(jobs.get()), gate, background)


if __name__ == "__main__":
    main()
