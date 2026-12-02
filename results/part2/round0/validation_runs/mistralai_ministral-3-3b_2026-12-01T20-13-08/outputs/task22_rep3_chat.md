# Slicey chat - 2026-12-01 21:02:20

## You

Create a curve markup named `Benchmark Curve` passing through these RAS control points in order: (0, 0, 0), (10, 5, 0), (20, 0, 5), and (30, 5, 10) mm.

### Tool call: run_python_in_slicer

```json
{
  "code": "# Create a curve markup named 'Benchmark Curve' with the given control points\ncurve = slicer.mrmlScene.AddNewNodeByClass(\"vtkMRMLMarkupsCurveNode\", \"Benchmark Curve\")\n# Add each control point in order\ncurve.AddControlPoint([0.0, 0.0, 0.0])\ncurve.AddControlPoint([10.0, 5.0, 0.0])\ncurve.AddControlPoint([20.0, 0.0, 5.0])\ncurve.AddControlPoint([30.0, 5.0, 10.0])\n\n# Print the node details to confirm creation\nprint(\"Curve Node Details:\")\nprint(f\"Name: {curve.GetName()}\")\nprint(f\"Number of Control Points: {curve.GetNumberOfControlPoints()}\")\npoints = [0]*3\nfor i in range(curve.GetNumberOfControlPoints()):\n    curve.GetNthControlPointPositionWorld(i, points)\n    print(f\"Control Point {i+1}: {points}\")"
}
```

**Result of run_python_in_slicer:**

```json
{"stdout": "Curve Node Details:\nName: Benchmark Curve\nNumber of Control Points: 4\nControl Point 1: [0, 0, 0]\nControl Point 2: [10.0, 5.0, 0.0]\nControl Point 3: [20.0, 0.0, 5.0]\nControl Point 4: [30.0, 5.0, 10.0]\n", "stderr": "", "success": true, "error": null, "result": null}
```

## Slicey

The curve markup named **Benchmark Curve** has been successfully created with the following control points in RAS coordinates:

- Control Point 1: (0, 0, 0) mm
- Control Point 2: (10, 5, 0) mm
- Control Point 3: (20, 0, 5) mm
- Control Point 4: (30, 5, 10) mm

The curve is now visible in the Slicer scene. Would you like to adjust its display properties or measure anything related to it?
