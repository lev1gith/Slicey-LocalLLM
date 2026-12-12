# Slicey chat - 2026-12-12 16:17:21

## You

Create a curve markup named `Benchmark Curve` passing through these RAS control points in order: (0, 0, 0), (10, 5, 0), (20, 0, 5), and (30, 5, 10) mm.

### Tool call: run_python_in_slicer

```json
{
  "code": "cls = \"vtkMRMLMarkupsCurveNode\"\nfound = [n for n in slicer.util.getNodesByClass(cls) if n.GetName() == \"Benchmark Curve\"]\ncurve = found[0] if found else slicer.mrmlScene.AddNewNodeByClass(cls, \"Benchmark Curve\")\ncurve.RemoveAllControlPoints()\ncurve.AddControlPoint([0.0, 0.0, 0.0])\ncurve.AddControlPoint([10.0, 5.0, 0.0])\ncurve.AddControlPoint([20.0, 0.0, 5.0])\ncurve.AddControlPoint([30.0, 5.0, 10.0])\nprint(curve.GetName(), curve.GetNumberOfControlPoints())"
}
```

**Result of run_python_in_slicer:**

```json
{"stdout": "Benchmark Curve 4\n", "stderr": "", "success": true, "error": null, "result": null}
```

## Slicey

The curve markup named **`Benchmark Curve`** has been successfully created with the four control points you specified. The curve now contains all four points in RAS coordinates: (0, 0, 0), (10, 5, 0), (20, 0, 5), and (30, 5, 10) mm.

Would you like to visualize or measure anything related to this curve?
