# Slicey chat - 2026-12-06 12:43:25

## You

Create a curve markup named `Benchmark Curve` passing through these RAS control points in order: (0, 0, 0), (10, 5, 0), (20, 0, 5), and (30, 5, 10) mm.

### Tool call: run_python_in_slicer

```json
{
  "code": "cls = 'vtkMRMLMarkupsCurveNode'\nname = 'Benchmark Curve'\nfound = [n for n in slicer.util.getNodesByClass(cls) if n.GetName() == name]\nif found:\n    node = found[0]\nelse:\n    node = slicer.mrmlScene.AddNewNodeByClass(cls, name)\nnode.RemoveAllControlPoints()\nnode.AddControlPoint([0.0, 0.0, 0.0])\nnode.AddControlPoint([10.0, 5.0, 0.0])\nnode.AddControlPoint([20.0, 0.0, 5.0])\nnode.AddControlPoint([30.0, 5.0, 10.0])\nprint(node.GetID(), node.GetName(), node.GetNumberOfControlPoints())"
}
```

**Result of run_python_in_slicer:**

```json
{"stdout": "vtkMRMLMarkupsCurveNode1 Benchmark Curve 4\n", "stderr": "", "success": true, "error": null, "result": null}
```

## Slicey

The curve markup named **Benchmark Curve** has been successfully created with the specified control points. Here is a summary of the node:

- **ID**: `vtkMRMLMarkupsCurveNode1`
- **Name**: `Benchmark Curve`
- **Number of Control Points**: 4

The curve now appears in your Slicer scene, passing through the coordinates: (0, 0, 0), (10, 5, 0), (20, 0, 5), and (30, 5, 10) mm.
