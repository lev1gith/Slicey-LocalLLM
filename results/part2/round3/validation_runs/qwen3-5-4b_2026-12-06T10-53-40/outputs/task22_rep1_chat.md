# Slicey chat - 2026-12-06 11:00:13

## You

Create a curve markup named `Benchmark Curve` passing through these RAS control points in order: (0, 0, 0), (10, 5, 0), (20, 0, 5), and (30, 5, 10) mm.

### Tool call: run_python_in_slicer

```json
{
  "code": "cls = 'vtkMRMLMarkupsCurveNode'\nname = 'Benchmark Curve'\nfound = [n for n in slicer.util.getNodesByClass(cls) if n.GetName() == name]\nif found:\n    node = found[0]\nelse:\n    node = slicer.mrmlScene.AddNewNodeByClass(cls, name)\nnode.RemoveAllControlPoints()\nnode.AddControlPoint([0.0, 0.0, 0.0])\nnode.AddControlPoint([10.0, 5.0, 0.0])\nnode.AddControlPoint([20.0, 0.0, 5.0])\nnode.AddControlPoint([30.0, 5.0, 10.0])\nnodes = slicer.util.getNodesByClass(\"vtkMRMLMarkupsNode\")\nprint(node.GetID(), node.GetName(), node.GetNumberOfControlPoints())\nfor i in range(node.GetNumberOfControlPoints()):\n    p = [0]*3\n    node.GetNthControlPointPositionWorld(i, p)\n    print(f\"  Point {i}: {p}\")"
}
```

**Result of run_python_in_slicer:**

```json
{"stdout": "vtkMRMLMarkupsCurveNode1 Benchmark Curve 4\n  Point 0: [0, 0, 0]\n  Point 1: [10.0, 5.0, 0.0]\n  Point 2: [20.0, 0.0, 5.0]\n  Point 3: [30.0, 5.0, 10.0]\n", "stderr": "", "success": true, "error": null, "result": null}
```

## Slicey

The curve markup "Benchmark Curve" has been created successfully in Slicer. It contains all 4 control points at your specified RAS coordinates:

| Point | X (mm) | Y (mm) | Z (mm) |
|-------|--------|--------|--------|
| 0     | 0      | 0      | 0      |
| 1     | 10     | 5      | 0      |
| 2     | 20     | 0      | 5      |
| 3     | 30     | 5      | 10     |

The node is now visible in your Slicer scene and can be displayed in the Markups view.
