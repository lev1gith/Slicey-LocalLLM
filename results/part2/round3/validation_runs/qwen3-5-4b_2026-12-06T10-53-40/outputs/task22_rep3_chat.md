# Slicey chat - 2026-12-06 11:23:49

## You

Create a curve markup named `Benchmark Curve` passing through these RAS control points in order: (0, 0, 0), (10, 5, 0), (20, 0, 5), and (30, 5, 10) mm.

### Tool call: run_python_in_slicer

```json
{
  "code": "cls = 'vtkMRMLMarkupsCurveNode'\nname = 'Benchmark Curve'\nfound = [n for n in slicer.util.getNodesByClass(cls) if n.GetName() == name]\nif found:\n    node = found[0]\nelse:\n    node = slicer.mrmlScene.AddNewNodeByClass(cls, name)\nnode.RemoveAllControlPoints()\nnode.AddControlPoint([0.0, 0.0, 0.0])\nnode.AddControlPoint([10.0, 5.0, 0.0])\nnode.AddControlPoint([20.0, 0.0, 5.0])\nnode.AddControlPoint([30.0, 5.0, 10.0])\ncount = len([n for n in slicer.util.getNodesByClass(cls) if n.GetName() == name])\nprint(node.GetID(), node.GetName(), node.GetNumberOfControlPoints())\np = [0]*3\nnode.GetNthControlPointPositionWorld(0, p); print(\"Point 1 (world):\", p)\nnode.GetNthControlPointPositionWorld(1, p); print(\"Point 2 (world):\", p)\nnode.GetNthControlPointPositionWorld(2, p); print(\"Point 3 (world):\", p)\nnode.GetNthControlPointPositionWorld(3, p); print(\"Point 4 (world):\", p)\nprint(count)"
}
```

**Result of run_python_in_slicer:**

```json
{"stdout": "vtkMRMLMarkupsCurveNode1 Benchmark Curve 4\nPoint 1 (world): [0, 0, 0]\nPoint 2 (world): [10.0, 5.0, 0.0]\nPoint 3 (world): [20.0, 0.0, 5.0]\nPoint 4 (world): [30.0, 5.0, 10.0]\n1\n", "stderr": "", "success": true, "error": null, "result": null}
```

## Slicey

Done! Created the `Benchmark Curve` markup with 4 control points:

- Point 1: (0, 0, 0) mm
- Point 2: (10, 5, 0) mm  
- Point 3: (20, 0, 5) mm
- Point 4: (30, 5, 10) mm

The curve is now visible in the Slicer scene with node ID `vtkMRMLMarkupsCurveNode1`.
