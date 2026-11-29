# Slicey chat - 2026-11-29 12:43:25

## You

Create a curve markup named `Benchmark Curve` passing through these RAS control points in order: (0, 0, 0), (10, 5, 0), (20, 0, 5), and (30, 5, 10) mm.

### Tool call: run_python_in_slicer

```json
{
  "code": "curve = slicer.mrmlScene.AddNewNodeByClass(\"vtkMRMLMarkupsCurveNode\", \"Benchmark Curve\")\nfor p in [(0,0,0),(10,5,0),(20,0,5),(30,5,10)]:\n    curve.AddControlPoint(vtk.vtkVector3d(*p))\npts=[curve.GetNthControlPointPositionVector(i) for i in range(curve.GetNumberOfControlPoints())]\n__execResult={\"name\":curve.GetName(),\"id\":curve.GetID(),\"points\":[list(p) for p in pts]}"
}
```

**Result of run_python_in_slicer:**

```json
{"stdout": "", "stderr": "", "success": true, "error": null, "result": {"name": "Benchmark Curve", "id": "vtkMRMLMarkupsCurveNode1", "points": [[0.0, 0.0, 0.0], [10.0, 5.0, 0.0], [20.0, 0.0, 5.0], [30.0, 5.0, 10.0]]}}
```

## Slicey

I created a curve markup named **Benchmark Curve** (`vtkMRMLMarkupsCurveNode1`) in your open Slicer scene. I read the points back from the node, and it has the 4 RAS control points in this order:

1. (0, 0, 0)
2. (10, 5, 0)
3. (20, 0, 5)
4. (30, 5, 10)

It uses Slicer's default curve type, so the line is a smooth spline through all four points rather than straight segments.
