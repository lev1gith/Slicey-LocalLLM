# Step 4: decides from an attempt's signals whether it failed, and later whether to escalate it.
# Calls no model.
from pathlib import Path
import sys

PIPELINE_DIR = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(PIPELINE_DIR))   # metrics.py lives in pipeline/
from metrics import load_run, split_infra
from ledger import similar_escalated, failed_verifications, calls_today

ERROR_LIMIT = 3  # passed attempts have a median of 0 errors; calibration will test other values
MIN_PASS_RATE = 0.2  # below this pass rate with the library, a new skill can't help the model
MAX_FAILED_VERIFICATIONS = 3  # escalations in a row whose skill didn't help, before stopping for that model
DAILY_BUDGET = 50  # max number of frontier calls per day
SIMILAR = 0.6  # word overlap at which two requests count as the same kind


# true if the attempt looks failed, from signals only (live use has no check)
def failed(signals):
    if signals["timed_out"]:
        return True
    if signals["final_ok"] is False:   # the last Python call errored; None = no Python call, checked next
        return True
    # it never acted in Slicer; in live use a request that needs no Slicer action would also land here
    if signals["n_python"] == 0:
        return True
    if signals["n_errors"] >= ERROR_LIMIT:
        return True
    return False


# each model's pass rate with a library, pooled over the runs below the given folders
# (infra errors and attempts without skills are left out); the detector's model profiles.
# Helps avoid escalations for a model that is too weak to do a task even with a skill
def load_profiles(folders):
    passes, attempts = {}, {}
    for folder in folders:
        for result_file in Path(folder).rglob("results.jsonl"):
            counted, _ = split_infra(load_run(result_file.parent))
            for r in counted:
                if not r.get("skills"):
                    continue   # a no-skills attempt says nothing about the model with the library
                passes[r["model"]] = passes.get(r["model"], 0) + bool(r.get("passed"))
                attempts[r["model"]] = attempts.get(r["model"], 0) + 1
    return {model: passes[model] / attempts[model] for model in attempts}


# whether a failed attempt goes to the frontier model, cheapest checks first.
# profiles: {model: pass rate with the library} from benchmark runs; a model without one counts as trusted.
# returns (decision, reason), decision is "ok", "skip" or "escalate"
def should_escalate(signals, model, request, entries, profiles, flagged=False):
    if not flagged and not failed(signals):
        return ("ok", "didn't fail")

    model_success_rate = profiles.get(model)
    if model_success_rate is not None and model_success_rate < MIN_PASS_RATE:
        return ("skip", f"model too weak ({model_success_rate:.0%} pass rate with the library)")

    was_escalated = similar_escalated(request, entries, SIMILAR)
    if was_escalated:
        return ("skip", f"already escalated as {was_escalated['id']}")

    failures = failed_verifications(model, entries)
    if failures >= MAX_FAILED_VERIFICATIONS:
        return ("skip", f"{failures} escalations in a row didn't help this model")

    if calls_today(entries) >= DAILY_BUDGET:
        return ("skip", f"frontier-call budget used up ({DAILY_BUDGET} per day)")

    if flagged:
        return ("escalate", "flagged by user")

    return ("escalate", "failed")


# python detector.py [run folders...]: compares failed() with the check results
if __name__ == "__main__":
    import sys
    from collections import Counter
    from calibrate import load_attempts
    rows = load_attempts(sys.argv[1:] or ["results/part2/round1"])
    counts = Counter((failed(r), r["passed"]) for r in rows)
    caught, false_alarm, missed = counts[(True, False)], counts[(True, True)], counts[(False, False)]
    print(f"{len(rows)} attempts: caught {caught}, missed {missed}, false alarms {false_alarm}, "
          f"correct ok {counts[(False, True)]}")
    print(f"recall {caught / (caught + missed):.0%}, precision {caught / (caught + false_alarm):.0%}")
