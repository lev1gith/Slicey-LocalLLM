import os
import runpy
from pathlib import Path
import slicer

CHECKS_DIR = Path(__file__).resolve().parent
CHECK_FILES = ["checkLoad.py", "checkMeasure.py", "checkView.py", "checkExport.py", "checkSegment.py", "checkExtended.py", "checkAdvancedA.py", "checkAdvancedB.py",
               "checkMoreViz.py", "checkMoreReg.py", "checkMoreSeg.py", "checkMoreQuant.py"] # checker files
TEST_FILES = CHECKS_DIR / "test_files"

DATA_CLASSES = ["vtkMRMLScalarVolumeNode", "vtkMRMLSegmentationNode",
                "vtkMRMLModelNode", "vtkMRMLMarkupsNode"]


class CheckContext:
    def __init__(self):
        self.failures = []
        self.test_files = str(TEST_FILES)

    def path(self, name):
        return f"{self.test_files}/{name}"

    def expect(self, cond, msg):
        if not cond:
            self.failures.append(msg)
        return cond

    def one_node(self, cls, name):
        nodes = [n for n in slicer.util.getNodesByClass(cls) if n.GetName() == name]
        if len(nodes) != 1:
            self.failures.append(f"expected 1 {cls} named '{name}', found {len(nodes)}")
            return None
        return nodes[0]

    def node_from_file(self, cls, filename):
        # find an input node by the file it was loaded from, whatever its name
        target = os.path.realpath(self.path(filename))
        nodes = []
        for n in slicer.util.getNodesByClass(cls):
            storage = n.GetStorageNode()
            path = storage.GetFileName() if storage else None
            if path and os.path.realpath(path) == target:
                nodes.append(n)
        if len(nodes) != 1:
            self.failures.append(f"expected 1 {cls} loaded from {filename}, found {len(nodes)}")
            return None
        return nodes[0]

    def count_data_nodes(self):
        return sum(1 for c in DATA_CLASSES
                for n in slicer.util.getNodesByClass(c)
                if not n.GetHideFromEditors())


def load_checks():
    checks = {}
    for name in CHECK_FILES:
        for task_id, fn in runpy.run_path(str(CHECKS_DIR / name))["CHECKS"].items():
            if task_id in checks:
                raise ValueError(f"task {task_id} checked twice ({name})")
            checks[task_id] = fn
    return checks


def run_check(task_id):
    fn = load_checks().get(task_id)
    if fn is None:
        return {"passed": None, "failures": ["no check for this task"]}
    slicer.app.processEvents()  # let views catch up with the model's last changes
    ctx = CheckContext()
    fn(ctx)
    return {"passed": not ctx.failures, "failures": ctx.failures}
