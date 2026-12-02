# Slicey chat - 2026-11-30 11:46:49

## You

Create a curve markup named `Benchmark Curve` passing through these RAS control points in order: (0, 0, 0), (10, 5, 0), (20, 0, 5), and (30, 5, 10) mm.

### Tool call: run_python_in_slicer

```json
{
  "code": "curve = slicer.mrmlScene.AddNewNodeByClass(\"vtkMRMLMarkupsCurveNode\", \"Benchmark Curve\")\ncurve.AddControlPoint([0, 0, 0])\ncurve.AddControlPoint([10, 5, 0])\ncurve.AddControlPoint([20, 0, 5])\ncurve.AddControlPoint([30, 5, 10])\n\n# Verify the curve was created correctly\nprint(f\"Curve name: {curve.GetName()}\")\nprint(f\"Number of control points: {curve.GetNumberOfControlPoints()}\")\npoints = [curve.GetNthControlPointPositionWorld(i) for i in range(curve.GetNumberOfControlPoints())]\nprint(\"Control points (RAS, mm):\", points)\nlength = curve.GetCurveLengthWorld()\nprint(f\"Curve length (mm): {length}\")\n\n# List all curves to verify uniqueness\ncurves = slicer.util.getNodesByClass(\"vtkMRMLMarkupsCurveNode\")\nprint(\"\\nAll curves in scene:\")\nfor c in curves:\n    print(f\"  - {c.GetName()} ({c.GetNumberOfControlPoints()} points)\")"
}
```

**Result of run_python_in_slicer:**

```json
{"stdout": "Curve name: Benchmark Curve\nNumber of control points: 4\nControl points (RAS, mm): [vtkmodules.vtkCommonDataModel.vtkVector3d([0.0, 0.0, 0.0]), vtkmodules.vtkCommonDataModel.vtkVector3d([10.0, 5.0, 0.0]), vtkmodules.vtkCommonDataModel.vtkVector3d([20.0, 0.0, 5.0]), vtkmodules.vtkCommonDataModel.vtkVector3d([30.0, 5.0, 10.0])]\nCurve length (mm): 36.3207013232414\n\nAll curves in scene:\n  - Benchmark Curve (4 points)\n", "stderr": "", "success": true, "error": null, "result": null}
```

## Slicey

The "Benchmark Curve" markup node has been successfully created in your Slicer scene with:

- **Name**: Benchmark Curve
- **Class**: vtkMRMLMarkupsCurveNode
- **Control points** (RAS, mm):
  - Point 0: [0, 0, 0]
  - Point 1: [10, 5, 0]
  - Point 2: [20, 0, 5]
  - Point 3: [30, 5, 10]
- **Curve length**: 36.32 mm

The curve is now visible in your Slicer scene and can be displayed using the Markups module or shown as a line in the slice/3D views.
