# Slicey chat - 2026-12-10 23:18:17

## You

Create a line markup named `50 mm Test Line` with endpoints at RAS coordinates (0, 0, 0) mm and (30, 40, 0) mm.

### Tool call: run_python_in_slicer

```json
{
  "code": "line = slicer.mrmlScene.AddNewNodeByClass(\"vtkMRMLMarkupsLineNode\", \"50 mm Test Line\")\nline.AddControlPoint([0.0, 0.0, 0.0])\nline.AddControlPoint([30.0, 40.0, 0.0])\n\n# Verify the line was created correctly\npts = slicer.util.getNodesByClass(\"vtkMRMLMarkupsNode\")\nprint([(n.GetName(), n.GetClassName(), n.GetNumberOfControlPoints()) for n in pts])\n\n# Get and print the control points to verify coordinates\np1 = [0.0, 0.0, 0.0]\np2 = [0.0, 0.0, 0.0]\nline.GetNthControlPointPositionWorld(0, p1)\nline.GetNthControlPointPositionWorld(1, p2)\nprint(f\"Point 1: {p1}\")\nprint(f\"Point 2: {p2}\")\n\n# Get the line length in mm\nlength = line.GetLineLengthWorld()\nprint(f\"Line length (mm): {length}\")"
}
```

**Result of run_python_in_slicer:**

```json
{"stdout": "[('50 mm Test Line', 'vtkMRMLMarkupsLineNode', 2)]\nPoint 1: [0.0, 0.0, 0.0]\nPoint 2: [30.0, 40.0, 0.0]\nLine length (mm): 50.0\n", "stderr": "", "success": true, "error": null, "result": null}
```

## Slicey

The line markup has been created successfully:

| Property | Value |
|----------|-------|
| **Name** | `50 mm Test Line` |
| **Class** | `vtkMRMLMarkupsLineNode` |
| **Control points** | 2 |
| **Point 1 (RAS)** | `[0.0, 0.0, 0.0]` |
| **Point 2 (RAS)** | `[30.0, 40.0, 0.0]` |
| **Line length** | `50.0 mm` |

The line has the expected length of 50 mm (calculated as √(30² + 40²) = 50).
