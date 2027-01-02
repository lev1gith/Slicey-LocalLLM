import json
import os
from pathlib import Path
import requests
import time
from datetime import datetime
from hashlib import sha256
import platform
import subprocess

RUNNER_DIR = Path(__file__).resolve().parent
Worker = RUNNER_DIR / "slicer_worker.py"
Result_dir = RUNNER_DIR.parent / "results"
TASKS_DIR = RUNNER_DIR.parent / "tasks"
TEST_FILES = RUNNER_DIR.parent / "checks" / "test_files"
SPLITS_FILE = RUNNER_DIR.parent / "skills" / "splits.json"
LIBRARY_VERSIONS = RUNNER_DIR.parent / "skills" / "library_version"
# Slicer's WebServer; live mode runs a second Slicer on another port
SLICER_URL = os.environ.get("SLICER_URL", "http://localhost:2016")
TIMEOUT_S = 150   # per attempt; live mode passes a longer one for long requests
# the HTTP wait goes past the worker's own time limit by this much, for saving the scene and chat after it
SAVE_MARGIN_S = 150

def main(model, path, task_ids=None, repeats=1, skills="", mode="full", budget=None, slicer_url=SLICER_URL,
         timeout=TIMEOUT_S):
    path = TASKS_DIR / path
    if path.suffix == ".json":
        tasks = load_json_tasks(path)
    elif path.suffix == ".md":
        tasks = parse_md(path)
    else:
        raise ValueError(f"Unsupported task file: {path.name}")

    if task_ids:
        missing = task_ids - {t["id"] for t in tasks}
        if missing:
            raise ValueError(f"Unknown task ids: {sorted(missing)}")
        tasks = [t for t in tasks if t["id"] in task_ids]

    for task in tasks:
        task["prompt"] = task["prompt"].replace("{TEST_FILES}", str(TEST_FILES))

    run_id, run_dir = new_run_dir(model)
    library_hash = skills_hash(skills)
    bench_computer = machine()
    library_version = skills_version(library_hash)
    scenes_dir = run_dir / "outputs" # worker saves each task's scene here as .mrb
    scenes_dir.mkdir(exist_ok=True)
    print(f"Run {run_id} -> {run_dir}", flush=True)

    # load skills before the first run at each iteration, so loading them doesn't affect the
    # task completion time
    send_warmup_prompt(model, skills, mode, budget, slicer_url, timeout)

    # the model sometimes saves over an input file or writes new files next to them; keep a
    # copy of the inputs and put them back after each task, so one task cannot spoil the next
    fixtures = {f: f.read_bytes() for f in TEST_FILES.iterdir() if f.is_file()}

    for repeat in range(1, repeats + 1):
        for task in tasks:
            print(f"{task['id']}: {task['prompt']}")

            # body of POST
            # Slicer's /slicer/exec returns the value of __execResult as JSON
            # (printed output is not returned), so pass the worker's RESULT there
            scene_file = scenes_dir / f"task{task['id']}_rep{repeat}_outp.mrb"
            code = build_code(task, model, str(scene_file), skills, mode, budget, timeout)
            start = time.perf_counter()
            try:
                response = requests.post(
                    f"{slicer_url}/slicer/exec",
                    data=code,
                    timeout=timeout + SAVE_MARGIN_S,
                )
                response.raise_for_status()
            except requests.exceptions.RequestException as e:
                record = {"outcome": "request_error", "reason": str(e)}
                # Slicer crashed or hangs: without a restart every later task would fail the same way
                restart = os.environ.get("SLICER_RESTART_CMD")
                if restart:
                    print(f"Slicer does not answer at task {task['id']}: restarting it", flush=True)
                    subprocess.run(restart, shell=True)
                    record["slicer_restarted"] = True
            else:
                try:
                    record = response.json()
                except ValueError:
                    record = {
                        "outcome": "code_error",
                        "reason": "non-JSON response",
                        "raw": response.text[-500:],
                    }
                if not isinstance(record, dict) or not record:
                    # {} means __execResult was never set by the worker
                    record = {
                        "outcome": "code_error",
                        "reason": "worker returned no result",
                        "raw": response.text[-500:],
                    }
            wall_s = round(time.perf_counter() - start, 2)
            changed = restore_fixtures(fixtures)
            if changed:
                record["fixtures_restored"] = changed
            record["task_id"] = task["id"]
            record["wall_s"] = wall_s
            record["repeat"] = repeat
            record["skills"] = skills
            record["skills_hash"] = library_hash
            record["skills_mode"] = mode
            record["skills_budget"] = budget
            record["skills_version"] = library_version
            record["machine"] = bench_computer
            record["run_id"] = run_id
            record["model"] = model
            record["timestamp"] = datetime.now().isoformat(timespec="seconds")

            print(f"  -> {record['outcome']}: {record.get('reason', '')} ({wall_s}s)", flush=True)
            append_record(run_dir, record)


def restore_fixtures(fixtures):
    """Put back input files the task changed and delete files it added next to them."""
    changed = []
    for f in TEST_FILES.iterdir():
        if f.is_file() and f not in fixtures:
            try:
                f.unlink()
                changed.append(f"removed {f.name}")
            except OSError:
                pass
    for f, content in fixtures.items():
        try:
            if not f.exists() or f.read_bytes() != content:
                f.write_bytes(content)
                changed.append(f"restored {f.name}")
        except OSError:
            pass
    return changed


# code that Slicer runs for one task: the worker reads the task from env variables
# and returns its RESULT through __execResult
def build_code(task, model, scene_file, skills, mode, budget, timeout=TIMEOUT_S):
    return (
        "import os, runpy\n"
        f"os.environ['SLICER_BENCH_TASK_JSON'] = {json.dumps(task)!r}\n"
        f"os.environ['SLICER_BENCH_MODEL'] = {model!r}\n"
        f"os.environ['SLICER_BENCH_SCENE_FILE'] = {scene_file!r}\n"
        f"os.environ['SLICER_BENCH_SKILLS'] = {skills!r}\n"
        f"os.environ['SLICER_BENCH_SKILLS_MODE'] = {mode!r}\n"
        f"os.environ['SLICER_BENCH_SKILLS_BUDGET'] = {str(budget or '')!r}\n"
        f"os.environ['SLICER_BENCH_TIMEOUT'] = {str(timeout)!r}\n"
        # no attribution header, so every task starts with the same prompt and hits LM Studio's cache
        "os.environ['CLAUDE_CODE_ATTRIBUTION_HEADER'] = '0'\n"
        f"__execResult = runpy.run_path({str(Worker)!r}, run_name='__main__')['RESULT']\n"
    )


# the first request after the model loads has an empty prompt cache, so LM Studio
# processes the whole system prompt (~40-90 s); one untimed request before the tasks fills it
def send_warmup_prompt(model, skills, mode, budget, slicer_url=SLICER_URL, timeout=TIMEOUT_S):
    task = {"id": "warmup", "prompt": "Reply with only OK. Do not call any tools."}
    code = build_code(task, model, "", skills, mode, budget, timeout)  # empty scene file: nothing is saved
    start = time.perf_counter()
    try:
        response = requests.post(f"{slicer_url}/slicer/exec", data=code, timeout=timeout + SAVE_MARGIN_S)
        response.raise_for_status()
    except requests.exceptions.RequestException as e:
        print(f"warmup failed, continuing without it: {e}", flush=True)
        return
    print(f"warmup: {time.perf_counter() - start:.1f} s", flush=True)


def append_record(run_dir, record):
    # open, write one line, close: each task is on disk before the next starts
    with open(run_dir / "results.jsonl", "a", encoding="utf-8") as f:
        f.write(json.dumps(record, ensure_ascii=False) + "\n")


def new_run_dir(model):
    safe_model = model.replace("/", "_")  # make sure "/" in model name doesn't create subfolder
    run_id = f"{safe_model}_{datetime.now().strftime('%Y-%m-%dT%H-%M-%S')}"
    run_dir = Result_dir / run_id
    run_dir.mkdir(parents=True, exist_ok=True)
    return run_id, run_dir


# short content hash of a skilsl library, sha256 over its md files (name+content) sorted by name
# none without skiils, same content -> same hash, wherever the folder is
def skills_hash(skills_folder):
    if skills_folder:
        h = sha256()
        for file in sorted(Path(skills_folder).glob("*.md")):
            h.update(file.name.encode())
            h.update(file.read_bytes())
        return h.hexdigest()[:12]
    return None


# benchmark computer specs, hostname, chip
def machine():
    hostname = platform.node()
    try:
        # macos chip
        mac_chip = subprocess.run(["sysctl", "-n", "machdep.cpu.brand_string"], capture_output=True, text=True).stdout.strip()
    except (OSError, subprocess.SubprocessError):
        mac_chip = ""

    if not mac_chip:
        chip_name = platform.processor() or platform.machine()  # windows, linux
    else:
        chip_name = mac_chip
    return f"{hostname}, {chip_name}"


# readable name of the library: the library_version folder with the same content hash
# none without skills or if none matches
def skills_version(library_hash):
    if not LIBRARY_VERSIONS.is_dir(): return None

    if library_hash:
        for version_folder in sorted(LIBRARY_VERSIONS.iterdir()):
            if version_folder.is_dir() and skills_hash(version_folder) == library_hash:
                return version_folder.name
        return None
    return None


def load_json_tasks(path):
    with open(path, encoding="utf-8") as task_json:
        return json.load(task_json)


def parse_md(path):
    text = Path(path).read_text(encoding="utf-8")
    tasks = []
    curr = None

    def flush(task):
        if task is None:
            return
        prompt = "\n".join(task["lines"]).strip()
        if not prompt:
            raise ValueError(f"Task {task['id']} has empty prompt")
        tasks.append({"id": task["id"], "prompt": prompt})

    for line in text.splitlines():
        if line.startswith("### "):
            flush(curr)
            heading = line[4:].strip()
            if " — " not in heading:
                raise ValueError("Bad task heading")
            task_id, _title = heading.split(" — ", maxsplit=1)
            curr = {"id": task_id.strip(), "lines": []}
        elif curr is not None:
            curr["lines"].append(line)
    flush(curr)  # last task

    ids = [t["id"] for t in tasks]
    if len(ids) != len(set(ids)):
        raise ValueError("Duplicate task ids in markdown file")

    if not tasks:
        raise ValueError(f"No tasks found in {path}")
    return tasks


def parse_task_ids(spec):
    # "01-08,11" -> {"01", ..., "08", "11"}; keeps zero-padding like "01"
    ids = set()
    for part in spec.split(","):
        part = part.strip()
        if "-" in part:
            start, end = part.split("-")
            width = len(start)
            ids.update(str(i).zfill(width) for i in range(int(start), int(end) + 1))
        elif part:
            ids.add(part)
    return ids


def load_split(name):
    if not SPLITS_FILE.exists():
        raise ValueError("Error, splits file doesn't exist. Run pipeline/split.py to create it")
    tasks = Path.read_text(SPLITS_FILE)
    splits = json.loads(tasks)
    return set(splits[name])

if __name__ == "__main__":
    import argparse
    p = argparse.ArgumentParser(description="Run Slicey benchmark tasks")
    p.add_argument("--model", default="qwen3-5-4b", help="model name as shown in Slicey")
    p.add_argument("--file", default="task_prompts.md", help="task file in tasks/")
    p.add_argument("--tasks", help='task ids, e.g. "01-08,11" (default: all)')
    p.add_argument("--split", choices=["train", "val", "test"], help="run only split x from skills/splits.json")
    p.add_argument("--skills", help="folder with the skills to use (default: no skills), eg skills/library")
    p.add_argument("--repeats", type=int, default=1, help="run each task N times")
    p.add_argument("--skills_mode", choices=["full", "bm25", "index", "hybrid"], default="full",
                   help="how skills reach the model: full = the whole library, bm25 = the best matches for the task, "
                        "index = a list the model opens skills from, hybrid = bm25 plus the index of the rest")
    p.add_argument("--skills_budget", type=int,
                   help="max characters of whole skills in the prompt, needed for bm25 and hybrid, eg 12000")
    p.add_argument("--slicer_url", default=SLICER_URL, help="address of the Slicer WebServer (default: %(default)s)")
    p.add_argument("--timeout", type=int, default=TIMEOUT_S, help="seconds per attempt (default: %(default)s)")
    args = p.parse_args()
    if args.tasks and args.split:
        p.error("use either --tasks or --split, not both")

    if args.tasks:
        selected_ids = parse_task_ids(args.tasks)
    elif args.split:
        selected_ids = load_split(args.split)
    else:
        selected_ids = None

    if args.skills_mode != "full" and not args.skills:
        p.error(f"--skills_mode {args.skills_mode} needs --skills")
    if args.skills_mode in ("bm25", "hybrid") and not args.skills_budget:
        p.error(f"--skills_mode {args.skills_mode} needs --skills_budget")

    selected_skills = ""
    if args.skills:
        folder = Path(args.skills).resolve()
        if (not folder.is_dir()):
            p.error(f"Folder doesn't exist {folder}")
        selected_skills = str(folder)
    main(model=args.model, path=args.file,
         task_ids = selected_ids,
         repeats=args.repeats, skills=selected_skills, mode=args.skills_mode, budget=args.skills_budget, slicer_url=args.slicer_url,
         timeout=args.timeout)
