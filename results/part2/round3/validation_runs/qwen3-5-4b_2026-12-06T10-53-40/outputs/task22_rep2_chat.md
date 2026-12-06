# Slicey chat - 2026-12-06 11:12:14

## You

Create a curve markup named `Benchmark Curve` passing through these RAS control points in order: (0, 0, 0), (10, 5, 0), (20, 0, 5), and (30, 5, 10) mm.

### Tool call: run_python_in_slicer

```json
{
  "code": "cls = 'vtkMRMLMarkupsCurveNode'\nname = 'Benchmark Curve'\nfound = [n for n in slicer.util.getNodesByClass(cls) if n.GetName() == name]\nif found:\n    node = found[0]\nelse:\n    node = slicer.mrmlScene.AddNewNodeByClass(cls, name)\nnode.RemoveAllControlPoints()\nnode.AddControlPoint([0.0, 0.0, 0.0])\nnode.AddControlPoint([10.0, 5.0, 0.0])\nnode.AddControlPoint([20.0, 0.0, 5.0])\nnode.AddControlPoint([30.0, 5.0, 10.0])\np = [0]*3\nnode.GetNthControlPointPositionWorld(0, p)\ncount = len([n for n in slicer.util.getNodesByClass(cls) if n.GetName() == name])\nprint(node.GetID(), node.GetName(), node.GetNumberOfControlPoints(), p)"
}
```

**Result of run_python_in_slicer:**

```json
{"stdout": "vtkMRMLMarkupsCurveNode1 Benchmark Curve 4 [0, 0, 0]\n", "stderr": "", "success": true, "error": null, "result": null}
```

## Slicey

The curve markup "Benchmark Curve" has been created successfully with 4 control points at RAS coordinates (in mm):

| Index | Position (RAS) |
|-------|-----------------|
| 0     | (0, 0, 0)       |
| 1     | (10, 5, 0)      |
| 2     | (20, 0, 5)      |
| 3     | (30, 5, 10)     |

The node ID is `vtkMRMLMarkupsCurveNode1` and it's now visible in the Slicer markups display.
