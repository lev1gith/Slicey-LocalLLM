# Step 4: the ledger of escalation decisions (escalations.jsonl), one line per decision, escalate or not:
# what was asked, by which model, whether the frontier was called and whether the new skill helped.
# The detector reads it to keep frontier calls rare (budget, no repeat escalations, models it doesn't help).
import json
import sys
from pathlib import Path
from datetime import datetime, date
sys.path.insert(0, str(Path(__file__).resolve().parent.parent))   # pipeline/, for tokenize
from retrieve import tokenize

# default ledger; every function takes another file, e.g. for tests or a separate experiment
LEDGER_FILE = Path(__file__).resolve().parent.parent.parent / "results" / "part4" / "escalations.jsonl"


# all entries, oldest first; [] if there's no ledger yet
def load_ledger(ledger_file=LEDGER_FILE):
    if not Path(ledger_file).exists():
        return []
    lines = Path(ledger_file).read_text(encoding="utf-8").splitlines()
    return [json.loads(line) for line in lines if line.strip()]


# adds one decision to the ledger with the next id (eg esc-0001) and current time, return the entry
def append(entry, ledger_file=LEDGER_FILE):
    entry["id"] = f"esc-{len(load_ledger(ledger_file)) + 1:04d}"
    entry["time"] = datetime.now().isoformat(timespec="seconds")

    Path(ledger_file).parent.mkdir(parents=True, exist_ok=True)
    with open(ledger_file, "a", encoding="utf-8") as ledger:
        ledger.write(json.dumps(entry) + "\n")

    return entry


# changes one entry in place (eg verified after the verify runs) and rewrites the file
# KeyError if the id isn't in the ledger
def update(entry_id, fields, ledger_file=LEDGER_FILE):
    entries = load_ledger(ledger_file)
    matches = [entry for entry in entries if entry.get("id") == entry_id]
    if not matches:
        raise KeyError(f"no ledger entry {entry_id}")
    matches[0].update(fields)

    # write a temporary file and swap it in, so a crash can't leave a half-written ledger
    tmp = Path(ledger_file).with_suffix(".tmp")
    tmp.write_text("".join(json.dumps(entry) + "\n" for entry in entries), encoding="utf-8")
    tmp.replace(ledger_file)
    return matches[0]


# number of frontier calls made today, for the frontier call budget
def calls_today(entries):
    today = date.today().isoformat()
    return sum(1 for entry in entries
               if entry.get("frontier_called") and entry.get("time", "").startswith(today))


# an earlier escalated request similar to this one(word overlap >= threshold), or None
# stops the same kind of requests from being escalated twice; an "infra" escalation taught nothing,
# so it doesn't block a retry
def similar_escalated(request, entries, threshold=0.6):
    words = set(tokenize(request))
    for entry in entries:
        if entry.get("decision") == "escalate" and entry.get("outcome") != "infra":
            other = set(tokenize(entry.get("request", "")))

            if not words | other:
                continue
            similarity = len(words & other) / len(words | other)
            if similarity >= threshold:
                return entry
    return None


# how many of this model's most recent escalations failed verification in a row(a success ends the streak)
# the detector stops escalating for the model after a few
def failed_verifications(model, entries):
    count = 0
    for entry in reversed(entries):
        if entry.get("decision") == "escalate" and entry.get("model") == model:
            verified = entry.get("verified")
            if verified is None:
                continue
            if verified is False:
                count += 1
            else:
                break
    return count
