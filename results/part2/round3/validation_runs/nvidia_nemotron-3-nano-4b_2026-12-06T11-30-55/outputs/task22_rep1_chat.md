# Slicey chat - 2026-12-06 11:39:39

## You

Create a curve markup named `Benchmark Curve` passing through these RAS control points in order: (0, 0, 0), (10, 5, 0), (20, 0, 5), and (30, 5, 10) mm.

### Tool call: run_python_in_slicer

```json
{
  "code": "cls = 'vtkMRMLMarkupsCurveNode'\nname = 'Benchmark Curve'\nfound = [n for n in slicer.util.getNodesByClass(cls) if n.GetName() == name]\nif found:\n    node = found[0]\nelse:\n    node = slicer.mrmlScene.AddNewNodeByClass(cls, name)\nnode.RemoveAllControlPoints()\npts = [(0.0, 0.0, 0.0), (10.0, 5.0, 0.0), (20.0, 0.0, 5.0), (30.0, 5.0, 10.0)]\nfor pt in pts:\n    node.AddControlPoint(pt)\np = [0]*3\nnode.GetNthControlPointPositionWorld(0, p)\ncount = len([n for n in slicer.util.getNodesByClass(cls) if n.GetName() == name])\nprint(node.GetID(), node.GetName(), node.GetNumberOfControlPoints())"
}
```

**Result of run_python_in_slicer:**

```json
{"stdout": "vtkMRMLMarkupsCurveNode1 Benchmark Curve 4\n", "stderr": "", "success": true, "error": null, "result": null}
```
