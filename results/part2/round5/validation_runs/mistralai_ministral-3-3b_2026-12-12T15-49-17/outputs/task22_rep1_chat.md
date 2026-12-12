# Slicey chat - 2026-12-12 15:56:27

## You

Create a curve markup named `Benchmark Curve` passing through these RAS control points in order: (0, 0, 0), (10, 5, 0), (20, 0, 5), and (30, 5, 10) mm.

### Tool call: run_python_in_slicer

```json
{
  "code": "import slicer\n# Check if the curve markup already exists\nfound = [n for n in slicer.util.getNodesByClass('vtkMRMLMarkupsCurveNode') if n.GetName() == 'Benchmark Curve']\ncurve_node = found[0] if found else slicer.mrmlScene.AddNewNodeByClass('vtkMRMLMarkupsCurveNode', 'Benchmark Curve')\n# Clear existing control points and add new ones\ncurve_node.RemoveAllControlPoints()\npoints = [(0.0, 0.0, 0.0), (10.0, 5.0, 0.0), (20.0, 0.0, 5.0), (30.0, 5.0, 10.0)]\nfor point in points:\n    curve_node.AddControlPoint(point)\nprint('Curve markup created:', curve_node.GetName(), curve_node.GetNumberOfControlPoints())"
}
```

**Result of run_python_in_slicer:**

```json
{"stdout": "Curve markup created: Benchmark Curve 4\n", "stderr": "", "success": true, "error": null, "result": null}
```

## Slicey

The curve markup named **Benchmark Curve** has been successfully created with the four control points at RAS coordinates:
- (0.0, 0.0, 0.0)
- (10.0, 5.0, 0.0)
- (20.0, 0.0, 5.0)
- (30.0, 5.0, 10.0) mm.

The curve now has **4 control points** in the scene.
