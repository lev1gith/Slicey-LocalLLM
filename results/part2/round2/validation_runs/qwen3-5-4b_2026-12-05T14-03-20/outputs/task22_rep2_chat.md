# Slicey chat - 2026-12-05 14:28:56

## You

Create a curve markup named `Benchmark Curve` passing through these RAS control points in order: (0, 0, 0), (10, 5, 0), (20, 0, 5), and (30, 5, 10) mm.

### Tool call: run_python_in_slicer

```json
{
  "code": "# Create or get the curve markup node named \"Benchmark Curve\"\ncurve = slicer.mrmlScene.GetFirstNodeByName(\"Benchmark Curve\")\nif curve is None:\n    curve = slicer.mrmlScene.AddNewNodeByClass('vtkMRMLMarkupsCurveNode', 'Benchmark Curve')\n\n# Add control points in order\ncurve.AddControlPoint([0.0, 0.0, 0.0])\ncurve.AddControlPoint([10.0, 5.0, 0.0])\ncurve.AddControlPoint([20.0, 0.0, 5.0])\ncurve.AddControlPoint([30.0, 5.0, 10.0])\n\n# Print verification info\nprint(curve.GetID(), curve.GetName(), curve.GetNumberOfControlPoints())\np = [0]*3\ncurve.GetNthControlPointPositionWorld(0, p)\nfor i in range(curve.GetNumberOfControlPoints()):\n    pos = [0.0, 0.0, 0.0]\n    curve.GetNthControlPointPositionWorld(i, pos)\n    print(f\"Point {i}: {pos}\")\n\n# List all markups nodes to confirm\nprint([n.GetName() for n in slicer.util.getNodesByClass('vtkMRMLMarkupsCurveNode')])"
}
```

**Result of run_python_in_slicer:**

```json
{"stdout": "vtkMRMLMarkupsCurveNode1 Benchmark Curve 4\nPoint 0: [0.0, 0.0, 0.0]\nPoint 1: [10.0, 5.0, 0.0]\nPoint 2: [20.0, 0.0, 5.0]\nPoint 3: [30.0, 5.0, 10.0]\n['Benchmark Curve']\n", "stderr": "", "success": true, "error": null, "result": null}
```

## Slicey

Done! A `vtkMRMLMarkupsCurveNode` named "Benchmark Curve" has been created with 4 control points:

| Point | RAS (mm) |
|---|---|
| 0 | (0, 0, 0) |
| 1 | (10, 5, 0) |
| 2 | (20, 0, 5) |
| 3 | (30, 5, 10) |

The curve is now available in the scene and can be visualized in Slicer.
