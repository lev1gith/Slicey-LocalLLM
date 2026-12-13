# Step 4, benchmark mode: sends new tasks to a local model, lets the detector decide on each attempt
# (ok / skip / escalate), logs every decision in the ledger and escalates the ones it marks.
# Runs the benchmark and, for escalations, calls Claude: never start it while another benchmark runs.
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))   # pipeline/, for metrics
from metrics import split_infra, load_run
from signals import chat_signals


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


#
def handle_task(model, task_id, request, category, profiles, ledger_file):
    pass


#
def main(model, task_ids, profile_folder, ledger_file):
    pass
