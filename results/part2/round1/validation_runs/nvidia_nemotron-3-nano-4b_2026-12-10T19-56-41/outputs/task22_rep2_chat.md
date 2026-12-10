# Slicey chat - 2026-12-10 20:25:00

## You

Create a curve markup named `Benchmark Curve` passing through these RAS control points in order: (0, 0, 0), (10, 5, 0), (20, 0, 5), and (30, 5, 10) mm.

### Tool call: run_python_in_slicer

```json
{
  "code": "pts = slicer.mrmlScene.AddNewNodeByClass(\"vtkMRMLMarkupsCurveNode\", \"Benchmark Curve\")\npts.AddControlPoint([0, 0, 0])\npts.AddControlPoint([10, 5, 0])\npts.AddControlPoint([20, 0, 5])\npts.AddControlPoint([30, 5, 10])\nprint(pts.GetID(), pts.GetName(), pts.GetNumberOfControlPoints())"
}
```

**Result of run_python_in_slicer:**

```json
{"stdout": "vtkMRMLMarkupsCurveNode1 Benchmark Curve 4\n", "stderr": "", "success": true, "error": null, "result": null}
```

## Slicey

Benchmark Curve (vtkMRMLMarkupsCurveNode1) created with 4 control points: (0,0,0), (10,5,0), (20,0,5), (30,5,10).
