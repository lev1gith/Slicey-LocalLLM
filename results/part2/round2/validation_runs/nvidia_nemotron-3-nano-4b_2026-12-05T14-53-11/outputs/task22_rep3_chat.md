# Slicey chat - 2026-12-05 15:38:45

## You

Create a curve markup named `Benchmark Curve` passing through these RAS control points in order: (0, 0, 0), (10, 5, 0), (20, 0, 5), and (30, 5, 10) mm.

### Tool call: run_python_in_slicer

```json
{
  "code": "cls = 'vtkMRMLMarkupsCurveNode'\nold = [n for n in slicer.util.getNodesByClass(cls) if n.GetName() == 'Benchmark Curve']\nline = old[0] if old else slicer.mrmlScene.AddNewNodeByClass(cls, 'Benchmark Curve')\nif line.GetNumberOfControlPoints() == 0:\n    line.AddControlPoint([0.0, 0.0, 0.0])\n    line.AddControlPoint([10.0, 5.0, 0.0])\n    line.AddControlPoint([20.0, 0.0, 5.0])\n    line.AddControlPoint([30.0, 5.0, 10.0])\nprint(line.GetID(), line.GetName(), line.GetNumberOfControlPoints())\nprint([n.GetName() for n in slicer.util.getNodesByClass(cls)])"
}
```

**Result of run_python_in_slicer:**

```json
{"stdout": "vtkMRMLMarkupsCurveNode1 Benchmark Curve 4\n['Benchmark Curve']\n", "stderr": "", "success": true, "error": null, "result": null}
```

## Slicey

The curve markup **`Benchmark Curve`** (class vtkMRMLMarkupsCurveNode) has been added to the scene with four control points at (0, 0, 0), (10, 5, 0), (20, 0, 5), and (30, 5, 10).
