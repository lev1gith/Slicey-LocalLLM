from pathlib import Path
from failure_summary import load_records, group_by_task, INFRA_ERRORS

def load_run(path):
    return load_records(path)

# split results into 2 lists, 1 where the run encountered an infra error
# and one where it didn't
def split_infra(records):
    non_infra_err_record = []
    infra_err_rec = []
    for record in records:
        if (record["outcome"] in INFRA_ERRORS):
            infra_err_rec.append(record)
            continue
        non_infra_err_record.append(record)
    return non_infra_err_record, infra_err_rec
