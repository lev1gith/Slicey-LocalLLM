# Step 4, benchmark mode: sends new tasks to a local model, lets the detector decide on each attempt
# (ok / skip / escalate), logs every decision in the ledger and escalates the ones it marks.
# Runs the benchmark and, for escalations, calls Claude: never start it while another benchmark runs.
import argparse
from pathlib import Path
import sys


sys.path.insert(0, str(Path(__file__).resolve().parent.parent))   # pipeline/, for metrics
from lint import load_prompts
from metrics import split_infra, load_run
from signals import chat_signals
from escalate import run_task, escalate, SKILLS_MODE, SKILLS_BUDGET
from detector import load_profiles, should_escalate
from ledger import load_ledger, append, LEDGER_FILE
from library import SKILLS_PATH
from build import ROOT, RESULTS_DIR


# (record, signals) of a run's first counted attempt; None if it was an infra error or has no chat log.
# Reads the full chat, not trim_chat: the detector's thresholds were calibrated on full chats
def attempt_signals(run_dir):
    run = Path(run_dir)
    counted, _ = split_infra(load_run(run))
    if len(counted) == 0:
        return None
    record = counted[0]
    chat_file = run / (record.get("chat_log") or "")
    if not record.get("chat_log") or not chat_file.exists():
        return None
    return record, chat_signals(chat_file.read_text(encoding="utf-8"), record)


# one request: a single run with the library, the detector's decision, a ledger line, and the
# escalation if the detector asks for it. Returns the final ledger entry, None for an infra error.
# passed (the check) is logged but not used for the decision, so the ledger shows how good the detector was
def handle_task(model, task_id, request, profiles, ledger_file, mode, budget):
    run = run_task(model, ["--tasks", task_id], 1, SKILLS_PATH, RESULTS_DIR / "part4" / "requests",
                   skills_mode=mode, skills_budget=budget)

    result = attempt_signals(run)
    if result is None:
        print(f"   task {task_id}: infra error or no chat log, skipped")
        return None

    record, signals = result
    entries = load_ledger(ledger_file)

    decision, reason = should_escalate(signals, model, request, entries, profiles)
    print(f"   task {task_id}: {decision} ({reason})")
    entry = append({"model": model,
                    "task_id": task_id,
                    "request": request,
                    "decision": decision,
                    "reason": reason,
                    "passed": record["passed"],
                    "run": str(run.relative_to(ROOT)),
                    "skills_mode": mode,
                    "skills_budget": budget,
                    "signals": signals}, ledger_file)

    if decision == "escalate":
        return escalate(entry, ledger_file)
    return entry


# sends each task to the model once (handle_task) and prints what happened to each; returns the entries
# (None for a task skipped as infra). Unknown task ids stop it before any run.
def main(model, task_ids, profile_folders, ledger_file=LEDGER_FILE, mode=SKILLS_MODE, budget=SKILLS_BUDGET):
    prompts = {t["id"]: t["prompt"] for t in load_prompts()}
    unknown = [t for t in task_ids if t not in prompts]
    if unknown:
        raise SystemExit(f"unknown task ids: {', '.join(unknown)}")

    profiles = load_profiles(profile_folders)
    if not profiles:
        print(f"no model profiles found in {[str(f) for f in profile_folders]}: every model counts as trusted")

    entries = [handle_task(model, task_id, prompts[task_id], profiles, ledger_file, mode, budget)
               for task_id in task_ids]

    print("\nsummary:")
    for task_id, entry in zip(task_ids, entries):
        if entry is None:
            print(f"   task {task_id}: skipped (infra)")
        else:
            outcome = f" -> {entry['outcome']}" if entry.get("outcome") else ""
            print(f"   task {task_id}: {entry['decision']} ({entry['reason']}){outcome}")
    done = [e for e in entries if e]
    decisions = {d: sum(e["decision"] == d for e in done) for d in ("ok", "skip", "escalate")}
    print(f"{len(task_ids)} tasks: {decisions['ok']} ok, {decisions['skip']} skip, "
          f"{decisions['escalate']} escalated (frontier calls {sum(bool(e.get('frontier_called')) for e in done)}, "
          f"accepted {sum(e.get('outcome') == 'accepted' for e in done)}), "
          f"{len(task_ids) - len(done)} skipped as infra")
    return entries


# python pipeline/step4-autoskill/run_tasks.py --model qwen3-5-4b --tasks 51 52 53
if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Step 4: new tasks -> detector -> escalation")
    parser.add_argument("--model", required=True)
    parser.add_argument("--tasks", nargs="+", required=True, help="task ids, e.g. 51 52 53")
    parser.add_argument("--profiles", nargs="+", type=Path,
                        default=[RESULTS_DIR / "part3" / "final_skills" / "test_runs"],
                        help="run folders with the library, for each model's pass rate")
    parser.add_argument("--ledger", type=Path, default=LEDGER_FILE)
    parser.add_argument("--skills_mode", choices=["full", "bm25", "index", "hybrid"], default=SKILLS_MODE,
                        help="how the skills reach the local model (default: %(default)s)")
    parser.add_argument("--skills_budget", type=int, default=SKILLS_BUDGET,
                        help="max characters of whole skills, for bm25 and hybrid (default: %(default)s)")
    args = parser.parse_args()
    main(args.model, [t.zfill(2) for t in args.tasks], args.profiles, args.ledger, args.skills_mode,
         args.skills_budget if args.skills_mode in ("bm25", "hybrid") else None)
