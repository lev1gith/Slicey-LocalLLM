# Slicey chat - 2026-12-04 20:21:05

## You

Create a curve markup named `Benchmark Curve` passing through these RAS control points in order: (0, 0, 0), (10, 5, 0), (20, 0, 5), and (30, 5, 10) mm.

### Tool call: run_python_in_slicer

```json
{
  "code": "curve = slicer.mrmlScene.AddNewNodeByClass('vtkMRMLMarkupsCurveNode', 'Benchmark Curve')\npoints = [[0,0,0],[10,5,0],[20,0,5],[30,5,10]]\nfor p in points:\n    curve.AddControlPoint(p)\nprint(curve.GetName(), curve.GetClassName(), curve.GetNumberOfControlPoints())"
}
```

**Result of run_python_in_slicer:**

```json
{"stdout": "Benchmark Curve vtkMRMLMarkupsCurveNode 4\n", "stderr": "", "success": true, "error": null, "result": null}
```

## Slicey

Benchmark Curve  
vtkMRMLMarkupsCurveNode  
4
