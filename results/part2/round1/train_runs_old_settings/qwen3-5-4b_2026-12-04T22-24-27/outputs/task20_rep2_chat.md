# Slicey chat - 2026-12-04 23:10:48

## You

Create a line markup named `50 mm Test Line` with endpoints at RAS coordinates (0, 0, 0) mm and (30, 40, 0) mm.

### Tool call: run_python_in_slicer

```json
{
  "code": "line = slicer.mrmlScene.AddNewNodeByClass(\"vtkMRMLMarkupsLineNode\", \"50 mm Test Line\")\nline.AddControlPoint([0, 0, 0])\nline.AddControlPoint([30, 40, 0])\nprint(line.GetName(), line.GetNumberOfControlPoints())"
}
```

**Result of run_python_in_slicer:**

```json
{"stdout": "50 mm Test Line 2\n", "stderr": "", "success": true, "error": null, "result": null}
```

### Tool call: run_python_in_slicer

```json
{
  "code": "line = slicer.util.getNode(\"50 mm Test Line\")\nlength = line.GetLineLengthWorld()\nprint(f\"Length: {length} mm\")"
}
```

**Result of run_python_in_slicer:**

```json
{"stdout": "Length: 50.0 mm\n", "stderr": "", "success": true, "error": null, "result": null}
```

## Slicey

Done! Created the line markup `50 mm Test Line` with endpoints at:
- Point 1: (0, 0, 0) mm
- Point 2: (30, 40, 0) mm

The line length is **50.0 mm** as expected from the Pythagorean theorem (√(30² + 40²) = 50).
