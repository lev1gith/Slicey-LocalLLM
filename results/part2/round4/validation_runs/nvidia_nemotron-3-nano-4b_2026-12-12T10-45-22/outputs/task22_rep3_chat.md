# Slicey chat - 2026-12-12 11:23:57

## You

Create a curve markup named `Benchmark Curve` passing through these RAS control points in order: (0, 0, 0), (10, 5, 0), (20, 0, 5), and (30, 5, 10) mm.

### Tool call: run_python_in_slicer

```json
{
  "code": "def getOrCreate(cls, name):\n    found = [n for n in slicer.util.getNodesByClass(cls) if n.GetName() == name]\n    for extra in found[1:]:\n        slicer.mrmlScene.RemoveNode(extra)\n    return found[0] if found else slicer.mrmlScene.AddNewNodeByClass(cls, name)\n\ncurve = getOrCreate(\"vtkMRMLMarkupsCurveNode\", \"Benchmark Curve\")\nif len(curve.GetControlPoints()) > 0:\n    for i in range(curve.GetNumberOfControlPoints()):\n        curve.RemoveAllControlPoints()\nfor pt in [(0,0,0), (10,5,0), (20,0,5), (30,5,10)]:\n    curve.AddControlPoint(pt)\np = [0]*3\ncurve.GetNthControlPointPositionWorld(0, p)\nprint(curve.GetName(), curve.GetNumberOfControlPoints(), p)\nlength = curve.GetCurveLengthWorld()\nprint(length)\nprint([n.GetName() for n in slicer.util.getNodesByClass(\"vtkMRMLMarkupsNode\")])"
}
```

**Result of run_python_in_slicer:**

```json
{"stdout": "", "stderr": "", "success": false, "error": "Traceback (most recent call last):\n  File \"/Applications/3D Slicer 5.13.0 2026-10-30.app/Contents/Extensions-35439/Sandbox/lib/Slicer-5.13/qt-scripted-modules/SliceyLib/PythonExecutor.py\", line 117, in executeInProcess\n    exec(code, execGlobals)\n  File \"<string>\", line 8, in <module>\nAttributeError: 'MRMLCorePython.vtkMRMLMarkupsCurveNode' object has no attribute 'GetControlPoints'. Did you mean: 'AddControlPoint'?\n", "result": null}
```

### Tool call: run_python_in_slicer

```json
{
  "code": "print(\"Testing\")\ncurve = getOrCreate(\"vtkMRMLMarkupsCurveNode\", \"Benchmark Curve\")\nprint(curve.GetName(), curve.GetNumberOfControlPoints())"
}
```

**Result of run_python_in_slicer:**

```json
{"stdout": "Testing\n", "stderr": "", "success": false, "error": "Traceback (most recent call last):\n  File \"/Applications/3D Slicer 5.13.0 2026-10-30.app/Contents/Extensions-35439/Sandbox/lib/Slicer-5.13/qt-scripted-modules/SliceyLib/PythonExecutor.py\", line 117, in executeInProcess\n    exec(code, execGlobals)\n  File \"<string>\", line 2, in <module>\nNameError: name 'getOrCreate' is not defined\n", "result": null}
```
