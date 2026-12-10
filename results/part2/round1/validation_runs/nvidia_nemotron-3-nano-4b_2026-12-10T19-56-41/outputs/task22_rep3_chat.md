# Slicey chat - 2026-12-10 20:41:38

## You

Create a curve markup named `Benchmark Curve` passing through these RAS control points in order: (0, 0, 0), (10, 5, 0), (20, 0, 5), and (30, 5, 10) mm.

### Tool call: run_python_in_slicer

```json
{
  "code": "pts = slicer.mrmlScene.AddNewNodeByClass(\"vtkMRMLMarkupsCurveNode\", \"Benchmark Curve\")\nfor x, y, z in [(0, 0, 0), (10, 5, 0), (20, 0, 5), (30, 5, 10)]:\n    pts.AddControlPoint([x, y, z])\nprint(pts.GetName(), pts.GetClassName(), pts.GetNumberOfControlPoints())"
}
```

**Result of run_python_in_slicer:**

```json
{"stdout": "Benchmark Curve vtkMRMLMarkupsCurveNode 4\n", "stderr": "", "success": true, "error": null, "result": null}
```

## Slicey

The curve markup `Benchmark Curve` has been created as a `vtkMRMLMarkupsCurveNode`. It contains exactly 4 control points with RAS coordinates: (0, 0, 0), (10, 5, 0), (20, 0, 5), and (30, 5, 10) mm in the specified order.
