# Slicey chat - 2026-12-06 12:14:31

## You

Create a curve markup named `Benchmark Curve` passing through these RAS control points in order: (0, 0, 0), (10, 5, 0), (20, 0, 5), and (30, 5, 10) mm.

### Tool call: run_python_in_slicer

```json
{
  "code": "name = 'Benchmark Curve'\ncls = 'vtkMRMLMarkupsCurveNode'\nfound = [n for n in slicer.util.getNodesByClass(cls) if n.GetName() == name]\nif found:\n    node = found[0]\nelse:\n    node = slicer.mrmlScene.AddNewNodeByClass(cls, name)\nnode.RemoveAllControlPoints()\npoints = [[0,0,0], [10,5,0], [20,0,5], [30,5,10]]\nfor p in points:\n    node.AddControlPoint(p)\nprint(node.GetID(), node.GetName(), node.GetNumberOfControlPoints())"
}
```

**Result of run_python_in_slicer:**

```json
{"stdout": "vtkMRMLMarkupsCurveNode1 Benchmark Curve 4\n", "stderr": "", "success": true, "error": null, "result": null}
```

### Tool call: run_python_in_slicer

```json
{
  "code": "nodes = slicer.util.getNodesByClass(\"vtkMRMLMarkupsNode\")\nprint([(n.GetName(), n.GetClassName(), n.GetNumberOfControlPoints()) for n in nodes])"
}
```

**Result of run_python_in_slicer:**

```json
{"stdout": "[('Benchmark Curve', 'vtkMRMLMarkupsCurveNode', 4)]\n", "stderr": "", "success": true, "error": null, "result": null}
```

## Slicey

Benchmark Curve vtkMRMLMarkupsCurveNode 4
