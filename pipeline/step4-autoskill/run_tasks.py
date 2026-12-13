# Step 4, benchmark mode: sends new tasks to a local model, lets the detector decide on each attempt
# (ok / skip / escalate), logs every decision in the ledger and escalates the ones it marks.
# Runs the benchmark and, for escalations, calls Claude: never start it while another benchmark runs.
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))   # pipeline/, for metrics
from metrics import split_infra, load_run
from signals import chat_signals
from escalate import run_task, escalate
from detector import should_escalate
from ledger import load_ledger, append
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
def handle_task(model, task_id, request, category, profiles, ledger_file):
    run = run_task(model, task_id, 1, SKILLS_PATH, RESULTS_DIR / "part4" / "requests")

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
                    "passed": bool(record["passed"]),
                    "run": str(run.relative_to(ROOT)),
                    "signals": signals}, ledger_file)

    if decision == "escalate":
        return escalate(entry, category, ledger_file)
    return entry


#
def main(model, task_ids, profile_folder, ledger_file):
    pass
