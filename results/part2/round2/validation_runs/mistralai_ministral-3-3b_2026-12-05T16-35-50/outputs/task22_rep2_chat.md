# Slicey chat - 2026-12-05 16:54:52

## You

Create a curve markup named `Benchmark Curve` passing through these RAS control points in order: (0, 0, 0), (10, 5, 0), (20, 0, 5), and (30, 5, 10) mm.

### Tool call: run_python_in_slicer

```json
{
  "code": "# Create a curve markup named 'Benchmark Curve' with the given control points\ncurve_node = slicer.mrmlScene.AddNewNodeByClass(\"vtkMRMLMarkupsCurveNode\", \"Benchmark Curve\")\n\n# Add control points in RAS coordinates (mm)\ncurve_node.AddControlPoint([0.0, 0.0, 0.0])\ncurve_node.AddControlPoint([10.0, 5.0, 0.0])\ncurve_node.AddControlPoint([20.0, 0.0, 5.0])\ncurve_node.AddControlPoint([30.0, 5.0, 10.0])\n\n# Print the node details to confirm creation\nprint(\"Curve markup created:\", curve_node.GetName(), curve_node.GetNumberOfControlPoints())"
}
```

**Result of run_python_in_slicer:**

```json
{"stdout": "Curve markup created: Benchmark Curve 4\n", "stderr": "", "success": true, "error": null, "result": null}
```

## Slicey

The curve markup named **Benchmark Curve** has been successfully created with the four control points you specified. Here is a summary of its properties:

- **Name:** `Benchmark Curve`
- **Number of Control Points:** 4

You can now visualize this curve in Slicer by selecting it from the Markups panel or checking the scene for the new node. Would you like to measure anything related to this curve, such as its length?
