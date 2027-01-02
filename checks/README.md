# Checks

A check decides whether a task passed by looking at the Slicer scene the model left behind. The [runner](../runner/README.md) calls it after each attempt. Checks run inside Slicer, so they can't run from a plain terminal.

## Files

| File | What it does |
|---|---|
| `checkManager.py` | Finds the check for a task id and runs it (`run_check`); defines `CheckContext` |
| `checkLoad.py` | Loading data: tasks 01-08, 41 |
| `checkSegment.py` | Segmentation: tasks 09-18, 42, 43 |
| `checkMeasure.py` | Markups and measurements: tasks 19-25, 44, 45 |
| `checkView.py` | Views and display: tasks 26-33, 46 |
| `checkExport.py` | Saving and exporting files: tasks 34-40, 47, 48 |
| `checkExtended.py` | Extended set, mixed categories: tasks 67-96 |
| `checkAdvancedA.py` | Visualization (tasks 97-121) and registration (122-146) |
| `checkAdvancedB.py` | Segmentation and quantification: tasks 147-196 |
| `checkMoreViz.py` | Display, views, models, plots: tasks 197-246 |
| `checkMoreReg.py` | Transforms and registration: tasks 247-296 |
| `checkMoreSeg.py` | Segmentation: tasks 297-346 |
| `checkMoreQuant.py` | Measurements and statistics, with results written to files: tasks 347-396 |
| `test_files/` | Input data the tasks use; see [test_files/README.md](test_files/README.md) |

## How a check runs

- `checkManager.py` lists the check files in `CHECK_FILES`. Each one ends with a `CHECKS` dict that maps a task id (`"01"`) to a function. `load_checks` merges them and raises an error if a task id is in two files.
- `run_check(task_id)` looks the function up, gives the views a moment to update, calls `fn(ctx)` and returns `{"passed": ..., "failures": [...]}`. `passed` is true when `ctx.failures` is empty.
- A task **without a check** returns `passed: null` and the failure `no check for this task`. A check that raises an exception is recorded by the worker as `passed: null` with `checker_error`. In both cases the task isn't scored.

`CheckContext` (`ctx`) offers:

| Member | Use |
|---|---|
| `ctx.expect(cond, msg)` | records `msg` as a failure when `cond` is false; returns `cond` |
| `ctx.one_node(cls, name)` | the one node of that class and name, or a recorded failure and `None` |
| `ctx.node_from_file(cls, filename)` | the one node loaded from that test file, whatever its name |
| `ctx.count_data_nodes()` | number of volume, segmentation, model and markups nodes (hidden ones excluded), to catch "do not load other data" |
| `ctx.path(name)` | absolute path of a file in `test_files/` |

## Adding a check for a new task

1. Write `check_<id>(ctx)` in the check file of the matching category, and add it to that file's `CHECKS` dict. Follow the existing ones; record every problem with `ctx.expect` and return early when a node is missing.
2. Use the task id exactly as in the task file (`"49"`).

```python
def check_49(ctx):
    vol = ctx.one_node("vtkMRMLScalarVolumeNode", "MRHead NRRD")
    if vol is None:
        return  # one_node already recorded the failure
    ctx.expect(ctx.count_data_nodes() == 1, f"expected 1 data node, found {ctx.count_data_nodes()}")

CHECKS = {..., "49": check_49}
```

## Testing a check without a model

A check should fail on an empty scene and pass on a correct one. Set up both by hand in Slicer's Python console and call the check directly:

```python
import runpy
run_check = runpy.run_path("<repo>/checks/checkManager.py")["run_check"]
slicer.mrmlScene.Clear(0)
print(run_check("01"))   # empty scene -> passed: False
```

Then build the correct scene (for task 01, load `MRHead.nrrd` from `test_files/`) and run `run_check("01")` again; it should report `passed: True`.
