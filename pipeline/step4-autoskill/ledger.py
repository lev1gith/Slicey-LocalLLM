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
