# Slicey chat - 2026-12-12 10:11:15

## You

Create a curve markup named `Benchmark Curve` passing through these RAS control points in order: (0, 0, 0), (10, 5, 0), (20, 0, 5), and (30, 5, 10) mm.

### Tool call: run_python_in_slicer

```json
{
  "code": "def getOrCreate(cls, name):\n    found = [n for n in slicer.util.getNodesByClass(cls) if n.GetName() == name]\n    for extra in found[1:]:\n        slicer.mrmlScene.RemoveNode(extra)\n    return found[0] if found else slicer.mrmlScene.AddNewNodeByClass(cls, name)\n\ncurve = getOrCreate(\"vtkMRMLMarkupsCurveNode\", \"Benchmark Curve\")\ncurve.RemoveAllControlPoints()\ncurve.AddControlPoint([0.0, 0.0, 0.0])\ncurve.AddControlPoint([10.0, 5.0, 0.0])\ncurve.AddControlPoint([20.0, 0.0, 5.0])\ncurve.AddControlPoint([30.0, 5.0, 10.0])\n\nprint(curve.GetName(), curve.GetNumberOfControlPoints())\np = [0]*3\ncurve.GetNthControlPointPositionWorld(0, p)\nprint(\"First point:\", p)\nfor i in range(1, 4):\n    p = [0]*3\n    curve.GetNthControlPointPositionWorld(i, p)\n    print(f\"Point {i}:\", p)\n\nprint([n.GetName() for n in slicer.util.getNodesByClass(\"vtkMRMLMarkupsNode\")])"
}
```

**Result of run_python_in_slicer:**

```json
{"stdout": "Benchmark Curve 4\nFirst point: [0, 0, 0]\nPoint 1: [10.0, 5.0, 0.0]\nPoint 2: [20.0, 0.0, 5.0]\nPoint 3: [30.0, 5.0, 10.0]\n['Benchmark Curve']\n", "stderr": "", "success": true, "error": null, "result": null}
```

## Slicey

Done! Created a `vtkMRMLMarkupsCurveNode` named **Benchmark Curve** with all four control points in RAS coordinates:

| Point | X (mm) | Y (mm) | Z (mm) |
|-------|--------|--------|--------|
| 0     | 0      | 0      | 0      |
| 1     | 10     | 5      | 0      |
| 2     | 20     | 0      | 5      |
| 3     | 30     | 5      | 10     |

The curve is now visible in the Slicer scene.
