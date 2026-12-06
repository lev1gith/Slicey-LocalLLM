# Slicey chat - 2026-12-05 14:45:03

## You

Create a curve markup named `Benchmark Curve` passing through these RAS control points in order: (0, 0, 0), (10, 5, 0), (20, 0, 5), and (30, 5, 10) mm.

### Tool call: run_python_in_slicer

```json
{
  "code": "import slicer\ncls = 'vtkMRMLMarkupsCurveNode'\ncurve = slicer.mrmlScene.GetFirstNodeByName('Benchmark Curve')\nif curve is None:\n    curve = slicer.mrmlScene.AddNewNodeByClass(cls, 'Benchmark Curve')\nfor pt in [[0.0, 0.0, 0.0], [10.0, 5.0, 0.0], [20.0, 0.0, 5.0], [30.0, 5.0, 10.0]]:\n    curve.AddControlPoint(pt)\nprint(curve.GetID(), curve.GetName(), curve.GetNumberOfControlPoints())"
}
```

**Result of run_python_in_slicer:**

```json
{"stdout": "vtkMRMLMarkupsCurveNode1 Benchmark Curve 4\n", "stderr": "", "success": true, "error": null, "result": null}
```

### Tool call: run_python_in_slicer

```json
{
  "code": "nodes = slicer.util.getNodesByClass(\"vtkMRMLMarkupsCurveNode\")\nprint([(n.GetName(), n.GetClassName(), n.GetNumberOfControlPoints()) for n in nodes])"
}
```

**Result of run_python_in_slicer:**

```json
{"stdout": "[('Benchmark Curve', 'vtkMRMLMarkupsCurveNode', 4)]\n", "stderr": "", "success": true, "error": null, "result": null}
```

## Slicey

Done! Created the curve markup `Benchmark Curve` with the following properties:

| Property | Value |
|----------|--------|
| Name | Benchmark Curve |
| Class | vtkMRMLMarkupsCurveNode |
| Control Points | 4 |

Control points added in order (RAS coordinates in mm):
1. (0, 0, 0)
2. (10, 5, 0)
3. (20, 0, 5)
4. (30, 5, 10)
