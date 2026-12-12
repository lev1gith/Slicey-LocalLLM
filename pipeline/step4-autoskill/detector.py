# Step 4: decides from an attempt's signals whether it failed, and later whether to escalate it.
# Calls no model.
ERROR_LIMIT = 3  # passed attempts have a median of 0 errors; calibration will test other values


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
