# Slicey chat - 2026-12-04 21:00:59

## You

Create a curve markup named `Benchmark Curve` passing through these RAS control points in order: (0, 0, 0), (10, 5, 0), (20, 0, 5), and (30, 5, 10) mm.

### Tool call: run_python_in_slicer

```json
{
  "code": "curve = slicer.mrmlScene.AddNewNodeByClass(\"vtkMRMLMarkupsCurveNode\", \"Benchmark Curve\")\nfor point in [(0.0, 0.0, 0.0), (10.0, 5.0, 0.0), (20.0, 0.0, 5.0), (30.0, 5.0, 10.0)]:\n    curve.AddControlPoint(point)\nprint(curve.GetName(), curve.GetNumberOfControlPoints())"
}
```

**Result of run_python_in_slicer:**

```json
{"stdout": "Benchmark Curve 4\n", "stderr": "", "success": true, "error": null, "result": null}
```

### Tool call: run_python_in_slicer

```json
{
  "code": "nodes = slicer.util.getNodesByClass(\"vtkMRMLMarkupsCurveNode\")\nprint([(n.GetName(), n.GetNumberOfControlPoints()) for n in nodes])"
}
```

**Result of run_python_in_slicer:**

```json
{"stdout": "[('Benchmark Curve', 4)]\n", "stderr": "", "success": true, "error": null, "result": null}
```

## Slicey

The curve markup named **`Benchmark Curve`** has been successfully created with the following control points:

- (0.0, 0.0, 0.0)
- (10.0, 5.0, 0.0)
- (20.0, 0.0, 5.0)
- (30.0, 5.0, 10.0)

The curve contains **4 control points**, as confirmed by the printed output.
