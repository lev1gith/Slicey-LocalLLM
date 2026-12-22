# Step 4: the ledger of escalation decisions (escalations.jsonl), one line per decision, escalate or not:
# what was asked, by which model, whether the frontier was called and whether the new skill helped.
# The detector reads it to keep frontier calls rare (budget, no repeat escalations, models it doesn't help).
import json
import re
import sys
from contextlib import contextmanager
from pathlib import Path
from datetime import datetime, date
try:
    import fcntl   # macOS, Linux
except ImportError:
    fcntl = None
    import msvcrt  # Windows
sys.path.insert(0, str(Path(__file__).resolve().parent.parent))   # pipeline/, for tokenize
from retrieve import tokenize

# default ledger; every function takes another file, e.g. for tests or a separate experiment
LEDGER_FILE = Path(__file__).resolve().parent.parent.parent / "results" / "part4" / "escalations.jsonl"


# one process at a time inside: in live mode the watcher (the user's Slicer) and the job process both write
# the ledger. The lock is a separate file because update() replaces the ledger file itself
@contextmanager
def locked(ledger_file):
    lock = Path(ledger_file).with_suffix(".lock")
    lock.parent.mkdir(parents=True, exist_ok=True)
    with open(lock, "a+b") as f:
        if fcntl:
            fcntl.flock(f, fcntl.LOCK_EX)   # released when the file closes
            yield
        else:
            f.seek(0)
            msvcrt.locking(f.fileno(), msvcrt.LK_LOCK, 1)   # retries for 10 s, then OSError
            try:
                yield
            finally:
                f.seek(0)
                msvcrt.locking(f.fileno(), msvcrt.LK_UNLCK, 1)


# the entries without taking the lock, for use inside locked()
def _read(ledger_file):
    if not Path(ledger_file).exists():
        return []
    lines = Path(ledger_file).read_text(encoding="utf-8").splitlines()
    return [json.loads(line) for line in lines if line.strip()]


# all entries, oldest first; [] if there's no ledger yet. Locked, so it never sees a half-written line
# (and on Windows, update() can't replace a file another process has open)
def load_ledger(ledger_file=LEDGER_FILE):
    with locked(ledger_file):
        return _read(ledger_file)


# adds one decision to the ledger with the next id (eg esc-0001) and current time, return the entry
def append(entry, ledger_file=LEDGER_FILE):
    with locked(ledger_file):   # the id comes from the count, so counting and writing go together
        entry["id"] = f"esc-{len(_read(ledger_file)) + 1:04d}"
        entry["time"] = datetime.now().isoformat(timespec="seconds")
        with open(ledger_file, "a", encoding="utf-8") as ledger:
            ledger.write(json.dumps(entry) + "\n")
    return entry


# changes one entry in place (eg verified after the verify runs) and rewrites the file
# KeyError if the id isn't in the ledger
def update(entry_id, fields, ledger_file=LEDGER_FILE):
    with locked(ledger_file):
        entries = _read(ledger_file)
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


# a request's words without the folders of its paths: live requests carry absolute paths whose ~12
# folder words made unrelated requests look alike; the file name (e.g. MRHead.nrrd) still counts
def request_words(request):
    return set(tokenize(re.sub(r"/[^\s`'\"]*/", "", request)))


# an earlier escalated request similar to this one(word overlap >= threshold), or None
# stops the same kind of requests from being escalated twice; an "infra" escalation taught nothing,
# so it doesn't block a retry
# shortcut: compares the requests alone, so short follow-ups from different chats ("now the left one") look
# alike; compare them with their earlier chat if that blocks real escalations
def similar_escalated(request, entries, threshold=0.6):
    words = request_words(request)
    for entry in entries:
        if entry.get("decision") == "escalate" and entry.get("outcome") != "infra":
            other = request_words(entry.get("request", ""))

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
