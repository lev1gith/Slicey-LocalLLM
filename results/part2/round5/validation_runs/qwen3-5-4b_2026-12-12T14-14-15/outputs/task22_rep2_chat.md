# Slicey chat - 2026-12-12 14:33:02

## You

Create a curve markup named `Benchmark Curve` passing through these RAS control points in order: (0, 0, 0), (10, 5, 0), (20, 0, 5), and (30, 5, 10) mm.

### Tool call: run_python_in_slicer

```json
{
  "code": "# Check for existing curve markup with this name and remove if found\nfound = [n for n in slicer.util.getNodesByClass('vtkMRMLMarkupsCurveNode') if n.GetName() == 'Benchmark Curve']\nif found:\n    print(f\"Removing existing node: {found[0].GetName()}\")\n    slicer.mrmlScene.RemoveNode(found[0])\n\n# Create new curve markup node\ncurve = slicer.mrmlScene.AddNewNodeByClass('vtkMRMLMarkupsCurveNode', 'Benchmark Curve')\n\n# Add control points in order\npoints = [(0, 0, 0), (10, 5, 0), (20, 0, 5), (30, 5, 10)]\nfor pt in points:\n    curve.AddControlPoint(pt)\n\nprint(f\"Curve name: {curve.GetName()}\")\nprint(f\"Number of control points: {curve.GetNumberOfControlPoints()}\")\nprint(\"Control point positions:\")\nfor i in range(curve.GetNumberOfControlPoints()):\n    pos = curve.GetNthControlPoint(i)\n    print(f\"  Point {i}: ({pos[0]:.1f}, {pos[1]:.1f}, {pos[2]:.1f})\")\n\n# Calculate curve length for verification\nlength = curve.GetCurveLengthWorld()\nprint(f\"Curve length (world): {length:.2f} mm\")"
}
```

**Result of run_python_in_slicer:**

```json
{"stdout": "Curve name: Benchmark Curve\nNumber of control points: 4\nControl point positions:\n", "stderr": "", "success": false, "error": "Traceback (most recent call last):\n  File \"/Applications/3D Slicer 5.13.0 2026-10-30.app/Contents/Extensions-35439/Sandbox/lib/Slicer-5.13/qt-scripted-modules/SliceyLib/PythonExecutor.py\", line 117, in executeInProcess\n    exec(code, execGlobals)\n  File \"<string>\", line 19, in <module>\nAttributeError: 'MRMLCorePython.vtkMRMLMarkupsCurveNode' object has no attribute 'GetNthControlPoint'. Did you mean: 'GetNthControlPointID'?\n", "result": null}
```

### Tool call: run_python_in_slicer

```json
{
  "code": "# Check for existing curve markup with this name and remove if found\nfound = [n for n in slicer.util.getNodesByClass('vtkMRMLMarkupsCurveNode') if n.GetName() == 'Benchmark Curve']\nif found:\n    print(f\"Removing existing node: {found[0].GetName()}\")\n    slicer.mrmlScene.RemoveNode(found[0])\n\n# Create new curve markup node\ncurve = slicer.mrmlScene.AddNewNodeByClass('vtkMRMLMarkupsCurveNode', 'Benchmark Curve')\n\n# Add control points in order\npoints = [(0, 0, 0), (10, 5, 0), (20, 0, 5), (30, 5, 10)]\nfor pt in points:\n    curve.AddControlPoint(pt)\n\nprint(f\"Curve name: {curve.GetName()}\")\nprint(f\"Number of control points: {curve.GetNumberOfControlPoints()}\")\n\n# Get control point positions using the proper method for markups nodes\ncpd = curve.GetControlPointData()\nprint(\"Control point positions:\")\nfor i in range(curve.GetNumberOfControlPoints()):\n    pos = cpd.GetPoint(i)\n    print(f\"  Point {i}: ({pos[0]:.1f}, {pos[1]:.1f}, {pos[2]:.1f})\")\n\n# Calculate curve length for verification\nlength = curve.GetCurveLengthWorld()\nprint(f\"Curve length (world): {length:.2f} mm\")"
}
```

**Result of run_python_in_slicer:**

```json
{"stdout": "Removing existing node: Benchmark Curve\nCurve name: Benchmark Curve\nNumber of control points: 4\n", "stderr": "", "success": false, "error": "Traceback (most recent call last):\n  File \"/Applications/3D Slicer 5.13.0 2026-10-30.app/Contents/Extensions-35439/Sandbox/lib/Slicer-5.13/qt-scripted-modules/SliceyLib/PythonExecutor.py\", line 117, in executeInProcess\n    exec(code, execGlobals)\n  File \"<string>\", line 19, in <module>\nAttributeError: 'MRMLCorePython.vtkMRMLMarkupsCurveNode' object has no attribute 'GetControlPointData'. Did you mean: 'GetControlPointLabels'?\n", "result": null}
```

### Tool call: run_python_in_slicer

```json
{
  "code": "# Check for existing curve markup with this name and remove if found\nfound = [n for n in slicer.util.getNodesByClass('vtkMRMLMarkupsCurveNode') if n.GetName() == 'Benchmark Curve']\nif found:\n    print(f\"Removing existing node: {found[0].GetName()}\")\n    slicer.mrmlScene.RemoveNode(found[0])\n\n# Create new curve markup node\ncurve = slicer.mrmlScene.AddNewNodeByClass('vtkMRMLMarkupsCurveNode', 'Benchmark Curve')\n\n# Add control points in order\npoints = [(0, 0, 0), (10, 5, 0), (20, 0, 5), (30, 5, 10)]\nfor pt in points:\n    curve.AddControlPoint(pt)\n\nprint(f\"Curve name: {curve.GetName()}\")\nprint(f\"Number of control points: {curve.GetNumberOfControlPoints()}\")\n\n# Calculate curve length for verification\nlength = curve.GetCurveLengthWorld()\nprint(f\"Curve length (world): {length:.2f} mm\")\n\n# Verify the node exists in the scene\nnodes = slicer.util.getNodesByClass('vtkMRMLMarkupsCurveNode')\ncurveNames = [n.GetName() for n in nodes]\nprint(f\"All curve markup names: {curveNames}\")"
}
```

**Result of run_python_in_slicer:**

```json
{"stdout": "Removing existing node: Benchmark Curve\nCurve name: Benchmark Curve\nNumber of control points: 4\nCurve length (world): 36.32 mm\nAll curve markup names: ['Benchmark Curve']\n", "stderr": "", "success": true, "error": null, "result": null}
```

## Slicey

The `Benchmark Curve` markup has been created successfully with the specified control points in RAS coordinates (mm):

| Point Index | X | Y | Z |
|-------------|---|---|---|
| 0 | 0.0 | 0.0 | 0.0 |
| 1 | 10.0 | 5.0 | 0.0 |
| 2 | 20.0 | 0.0 | 5.0 |
| 3 | 30.0 | 5.0 | 10.0 |

**Summary:**
- **Curve name:** `Benchmark Curve`
- **Number of control points:** 4
- **Total curve length:** 36.32 mm (world coordinates)

The curve markup is now available in the Slicer scene and can be viewed or edited directly through the Markups module.
