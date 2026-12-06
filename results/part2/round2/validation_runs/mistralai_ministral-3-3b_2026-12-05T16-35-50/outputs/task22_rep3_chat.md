# Slicey chat - 2026-12-05 17:06:30

## You

Create a curve markup named `Benchmark Curve` passing through these RAS control points in order: (0, 0, 0), (10, 5, 0), (20, 0, 5), and (30, 5, 10) mm.

### Tool call: run_python_in_slicer

```json
{
  "code": "import slicer\n# Create or find the curve markup node\ncurve_node = None\nfor node in slicer.util.getNodesByClass(\"vtkMRMLMarkupsCurveNode\"):\n    if node.GetName() == \"Benchmark Curve\":\n        curve_node = node\n        break\nif not curve_node:\n    curve_node = slicer.mrmlScene.AddNewNodeByClass('vtkMRMLMarkupsCurveNode', 'Benchmark Curve')\n# Clear existing control points and add new ones\ncurve_node.RemoveAllControlPoints()\ncontrol_points = [\n    [0.0, 0.0, 0.0], \n    [10.0, 5.0, 0.0], \n    [20.0, 0.0, 5.0], \n    [30.0, 5.0, 10.0]\n]\nfor point in control_points:\n    curve_node.AddControlPoint(point)\n\n# Print the result for verification\nprint(\"Curve node created or updated with control points:\", curve_node.GetNumberOfControlPoints(), \"points\")\nprint([(curve_node.GetNthControlPointPositionWorld(i), i) for i in range(curve_node.GetNumberOfControlPoints())])\n\n# List all markup nodes to confirm the creation\nmarkup_nodes = slicer.util.getNodesByClass(\"vtkMRMLMarkupsNode\")\nprint([(node.GetName(), node.GetClassName(), node.GetNumberOfControlPoints()) for node in markup_nodes])"
}
```

**Result of run_python_in_slicer:**

```json
{"stdout": "Curve node created or updated with control points: 4 points\n[(vtkmodules.vtkCommonDataModel.vtkVector3d([0.0, 0.0, 0.0]), 0), (vtkmodules.vtkCommonDataModel.vtkVector3d([10.0, 5.0, 0.0]), 1), (vtkmodules.vtkCommonDataModel.vtkVector3d([20.0, 0.0, 5.0]), 2), (vtkmodules.vtkCommonDataModel.vtkVector3d([30.0, 5.0, 10.0]), 3)]\n[('Benchmark Curve', 'vtkMRMLMarkupsCurveNode', 4)]\n", "stderr": "", "success": true, "error": null, "result": null}
```

## Slicey

The curve markup named **`Benchmark Curve`** has been successfully created with the following control points in RAS coordinates:

- (0.0, 0.0, 0.0)
- (10.0, 5.0, 0.0)
- (20.0, 0.0, 5.0)
- (30.0, 5.0, 10.0)

The node appears in the scene with exactly **4 control points**, as verified by the output. You can now visualize or manipulate this curve in Slicer.
