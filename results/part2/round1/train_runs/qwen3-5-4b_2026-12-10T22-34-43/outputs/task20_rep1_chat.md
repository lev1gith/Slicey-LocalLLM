# Slicey chat - 2026-12-10 22:46:32

## You

Create a line markup named `50 mm Test Line` with endpoints at RAS coordinates (0, 0, 0) mm and (30, 40, 0) mm.

### Tool call: run_python_in_slicer

```json
{
  "code": "# Create a line markup named \"50 mm Test Line\" with endpoints at (0, 0, 0) and (30, 40, 0)\nline = slicer.mrmlScene.AddNewNodeByClass(\"vtkMRMLMarkupsLineNode\", \"50 mm Test Line\")\nline.AddControlPoint([0.0, 0.0, 0.0])\nline.AddControlPoint([30.0, 40.0, 0.0])\n\n# Verify the line was created correctly\nprint(\"Line Name:\", line.GetName())\nprint(\"Number of control points:\", line.GetNumberOfControlPoints())\nprint(\"Line length (world):\", line.GetLineLengthWorld())\n\n# Find and print all lines to confirm uniqueness\nlines = slicer.util.getNodesByClass(\"vtkMRMLMarkupsLineNode\")\nprint(\"\\nAll lines in scene:\")\nfor n in lines:\n    print(f\"  {n.GetName()}: {n.GetNumberOfControlPoints()} points, length={n.GetLineLengthWorld():.2f} mm\")"
}
```

**Result of run_python_in_slicer:**

```json
{"stdout": "Line Name: 50 mm Test Line\nNumber of control points: 2\nLine length (world): 50.0\n\nAll lines in scene:\n  50 mm Test Line: 2 points, length=50.00 mm\n", "stderr": "", "success": true, "error": null, "result": null}
```

## Slicey

The line markup has been successfully created with the following details:

- **Name**: "50 mm Test Line"
- **Class**: vtkMRMLMarkupsLineNode
- **Control points**: 2 points at RAS coordinates (0, 0, 0) and (30, 40, 0)
- **Length**: 50.0 mm

The line geometry is correct: the distance between (0, 0, 0) and (30, 40, 0) is sqrt(30² + 40² + 0²) = 50 mm.
