# Slicey chat - 2026-12-12 12:06:41

## You

Create a curve markup named `Benchmark Curve` passing through these RAS control points in order: (0, 0, 0), (10, 5, 0), (20, 0, 5), and (30, 5, 10) mm.

### Tool call: run_python_in_slicer

```json
{
  "code": "curve = getOrCreate('vtkMRMLMarkupsCurveNode', 'Benchmark Curve')\ncurve.RemoveAllControlPoints()\ncurve.AddControlPoint([0.0, 0.0, 0.0])\ncurve.AddControlPoint([10.0, 5.0, 0.0])\ncurve.AddControlPoint([20.0, 0.0, 5.0])\ncurve.AddControlPoint([30.0, 5.0, 10.0])\nprint(curve.GetName(), curve.GetNumberOfControlPoints(), [p for p in curve.GetControlPoints()], [n.GetName() for n in slicer.util.getNodesByClass('vtkMRMLMarkupsNode')])"
}
```

**Result of run_python_in_slicer:**

```json
{"stdout": "", "stderr": "", "success": false, "error": "Traceback (most recent call last):\n  File \"/Applications/3D Slicer 5.13.0 2026-10-30.app/Contents/Extensions-35439/Sandbox/lib/Slicer-5.13/qt-scripted-modules/SliceyLib/PythonExecutor.py\", line 117, in executeInProcess\n    exec(code, execGlobals)\n  File \"<string>\", line 1, in <module>\nNameError: name 'getOrCreate' is not defined\n", "result": null}
```

### Tool call: run_python_in_slicer

```json
{
  "code": "def getOrCreate(cls, name):\n    found = [n for n in slicer.util.getNodesByClass(cls) if n.GetName() == name]\n    for extra in found[1:]:\n        slicer.mrmlScene.RemoveNode(extra)\n    return found[0] if found else slicer.mrmlScene.AddNewNodeByClass(cls, name)\n\ncurve = getOrCreate('vtkMRMLMarkupsCurveNode', 'Benchmark Curve')\ncurve.RemoveAllControlPoints()\ncurve.AddControlPoint([0.0, 0.0, 0.0])\ncurve.AddControlPoint([10.0, 5.0, 0.0])\ncurve.AddControlPoint([20.0, 0.0, 5.0])\ncurve.AddControlPoint([30.0, 5.0, 10.0])\n\nprint(curve.GetName(), curve.GetNumberOfControlPoints(), [p for p in curve.GetControlPoints()], [n.GetName() for n in slicer.util.getNodesByClass('vtkMRMLMarkupsNode')])"
}
```

**Result of run_python_in_slicer:**

```json
{"stdout": "", "stderr": "", "success": false, "error": "Traceback (most recent call last):\n  File \"/Applications/3D Slicer 5.13.0 2026-10-30.app/Contents/Extensions-35439/Sandbox/lib/Slicer-5.13/qt-scripted-modules/SliceyLib/PythonExecutor.py\", line 117, in executeInProcess\n    exec(code, execGlobals)\n  File \"<string>\", line 14, in <module>\nAttributeError: 'MRMLCorePython.vtkMRMLMarkupsCurveNode' object has no attribute 'GetControlPoints'. Did you mean: 'AddControlPoint'?\n", "result": null}
```

## Slicey

The `vtkMRMLMarkupsCurveNode` does not have a direct `GetControlPoints()` method. Instead, we can use the following approach to retrieve control points:

1. Use `GetNumberOfControlPoints()` to get the count.
2. Iterate over each point using `GetNthControlPointPositionWorld(i, p)` where `i` is the index and `p` is a list that will hold the coordinates.

Let's update the script accordingly.

### Tool call: run_python_in_slicer

```json
{
  "code": "def getOrCreate(cls, name):\n    found = [n for n in slicer.util.getNodesByClass(cls) if n.GetName() == name]\n    for extra in found[1:]:\n        slicer.mrmlScene.RemoveNode(extra)\n    return found[0] if found else slicer.mrmlScene.AddNewNodeByClass(cls, name)\n\ncurve = getOrCreate('vtkMRMLMarkupsCurveNode', 'Benchmark Curve')\ncurve.RemoveAllControlPoints()\n\n# Add control points in RAS coordinates\ncurve.AddControlPoint([0.0, 0.0, 0.0])\ncurve.AddControlPoint([10.0, 5.0, 0.0])\ncurve.AddControlPoint([20.0, 0.0, 5.0])\ncurve.AddControlPoint([30.0, 5.0, 10.0])\n\n# Retrieve control points\ncontrol_points = []\nfor i in range(curve.GetNumberOfControlPoints()):\n    p = [0.0]*3\n    curve.GetNthControlPointPositionWorld(i, p)\n    control_points.append(p)\n\nprint(\"Curve Name:\", curve.GetName(), \n      \"Number of Control Points:\", curve.GetNumberOfControlPoints(), \n      \"Control Points:\", control_points,\n      [n.GetName() for n in slicer.util.getNodesByClass('vtkMRMLMarkupsNode')])"
}
```

**Result of run_python_in_slicer:**

```json
{"stdout": "Curve Name: Benchmark Curve Number of Control Points: 4 Control Points: [[0.0, 0.0, 0.0], [10.0, 5.0, 0.0], [20.0, 0.0, 5.0], [30.0, 5.0, 10.0]] ['Benchmark Curve']\n", "stderr": "", "success": true, "error": null, "result": null}
```

## Slicey

The curve markup named **`Benchmark Curve`** has been successfully created with the following control points:

- **(0.0, 0.0, 0.0)**
- **(10.0, 5.0, 0.0)**
- **(20.0, 0.0, 5.0)**
- **(30.0, 5.0, 10.0)**

The node appears only once in the scene:
- **`Benchmark Curve`** (as expected).
