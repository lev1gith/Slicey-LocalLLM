# Slicey chat - 2026-12-04 19:37:42

## You

Create a curve markup named `Benchmark Curve` passing through these RAS control points in order: (0, 0, 0), (10, 5, 0), (20, 0, 5), and (30, 5, 10) mm.

### Tool call: run_python_in_slicer

```json
{
  "code": "curveNode = slicer.mrmlScene.AddNewNodeByClass(\"vtkMRMLMarkupsCurveNode\", \"Benchmark Curve\")\ncurveNode.AddControlPoint([0, 0, 0])\ncurveNode.AddControlPoint([10, 5, 0])\ncurveNode.AddControlPoint([20, 0, 5])\ncurveNode.AddControlPoint([30, 5, 10])\n\n# Verify the curve was created correctly\npoints = []\nfor i in range(curveNode.GetNumberOfControlPoints()):\n    p = [0]*3\n    curveNode.GetNthControlPointPositionWorld(i, p)\n    points.append(tuple(p))\n\nprint(\"Curve node:\", curveNode.GetName())\nprint(\"Class:\", curveNode.GetClassName())\nprint(\"Number of control points:\", curveNode.GetNumberOfControlPoints())\nprint(\"Control points (RAS mm):\", points)"
}
```

**Result of run_python_in_slicer:**

```json
{"stdout": "Curve node: Benchmark Curve\nClass: vtkMRMLMarkupsCurveNode\nNumber of control points: 4\nControl points (RAS mm): [(0, 0, 0), (10.0, 5.0, 0.0), (20.0, 0.0, 5.0), (30.0, 5.0, 10.0)]\n", "stderr": "", "success": true, "error": null, "result": null}
```

## Slicey

Done! Created the `Benchmark Curve` markup node with 4 control points:

| Control Point | X (mm) | Y (mm) | Z (mm) |
|--------------|--------|--------|--------|
| 0 | 0 | 0 | 0 |
| 1 | 10 | 5 | 0 |
| 2 | 20 | 0 | 5 |
| 3 | 30 | 5 | 10 |

The curve is now visible in Slicer.
