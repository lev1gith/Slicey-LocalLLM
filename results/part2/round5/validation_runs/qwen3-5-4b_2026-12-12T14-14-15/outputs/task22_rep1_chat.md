# Slicey chat - 2026-12-12 14:19:56

## You

Create a curve markup named `Benchmark Curve` passing through these RAS control points in order: (0, 0, 0), (10, 5, 0), (20, 0, 5), and (30, 5, 10) mm.

### Tool call: run_python_in_slicer

```json
{
  "code": "import slicer\n\n# Define the control points\npoints = [(0, 0, 0), (10, 5, 0), (20, 0, 5), (30, 5, 10)]\n\n# Find existing curve markup with this name\ncls = \"vtkMRMLMarkupsCurveNode\"\nfound = [n for n in slicer.util.getNodesByClass(cls) if n.GetName() == \"Benchmark Curve\"]\ncurve = found[0] if found else slicer.mrmlScene.AddNewNodeByClass(cls, \"Benchmark Curve\")\n\n# Remove any existing control points first\ncurve.RemoveAllControlPoints()\n\n# Add all control points in order\nfor point in points:\n    curve.AddControlPoint(point)\n\nprint(curve.GetName(), curve.GetNumberOfControlPoints())\nprint(\"Curves:\", [n.GetName() for n in slicer.util.getNodesByClass(cls)])"
}
```

**Result of run_python_in_slicer:**

```json
{"stdout": "Benchmark Curve 4\nCurves: ['Benchmark Curve']\n", "stderr": "", "success": true, "error": null, "result": null}
```

## Slicey

The `Benchmark Curve` markup has been successfully created with all four control points:

| Index | RAS coordinates (x, y, z) mm |
|-------|-------------------------------|
| 0     | (0, 0, 0)                     |
| 1     | (10, 5, 0)                    |
| 2     | (20, 0, 5)                    |
| 3     | (30, 5, 10)                   |

**Verification:**
- Curve node: `Benchmark Curve` ✓
- Number of control points: 4 ✓
