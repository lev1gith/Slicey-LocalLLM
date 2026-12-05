# Slicey chat - 2026-12-04 22:42:03

## You

Create a line markup named `50 mm Test Line` with endpoints at RAS coordinates (0, 0, 0) mm and (30, 40, 0) mm.

### Tool call: run_python_in_slicer

```json
{
  "code": "# Create line markup node\nline = slicer.mrmlScene.AddNewNodeByClass(\"vtkMRMLMarkupsLineNode\", \"50 mm Test Line\")\n\n# Add the two endpoints\nline.AddControlPoint([0.0, 0.0, 0.0])\nline.AddControlPoint([30.0, 40.0, 0.0])\n\n# Verify the line length in millimeters (should be sqrt(30^2 + 40^2) = 50 mm)\nlength = line.GetLineLengthWorld()\n\nprint(\"Node name:\", line.GetName())\nprint(\"Node class:\", line.GetClassName())\nprint(\"Number of control points:\", line.GetNumberOfControlPoints())\nprint(\"Endpoints: (0, 0, 0), (30, 40, 0)\")\nprint(\"Calculated length in mm:\", length)\n\n# Verify with getNodesByClass to ensure exactly one node exists\nnodes = slicer.util.getNodesByClass(\"vtkMRMLMarkupsLineNode\")\nprint(\"\\nAll line nodes in scene:\")\nfor n in nodes:\n    print(f\"  - {n.GetName()} ({len(n.GetControlPoints())} points, length={n.GetLineLengthWorld():.1f} mm)\")\n\n# Check if there's exactly one \"50 mm Test Line\" node\nexact_match = [n for n in slicer.util.getNodesByClass(\"vtkMRMLMarkupsLineNode\") if n.GetName() == \"50 mm Test Line\"]\nprint(f\"\\nFound {len(exact_match)} node(s) named '50 mm Test Line'\")\n\nif len(exact_match) == 1:\n    print(\"SUCCESS: Exactly one line markup node with the requested name was created.\")"
}
```

**Result of run_python_in_slicer:**

```json
{"stdout": "Node name: 50 mm Test Line\nNode class: vtkMRMLMarkupsLineNode\nNumber of control points: 2\nEndpoints: (0, 0, 0), (30, 40, 0)\nCalculated length in mm: 50.0\n\nAll line nodes in scene:\n", "stderr": "", "success": false, "error": "Traceback (most recent call last):\n  File \"/Applications/3D Slicer 5.13.0 2026-10-30.app/Contents/Extensions-35439/Sandbox/lib/Slicer-5.13/qt-scripted-modules/SliceyLib/PythonExecutor.py\", line 117, in executeInProcess\n    exec(code, execGlobals)\n  File \"<string>\", line 21, in <module>\nAttributeError: 'MRMLCorePython.vtkMRMLMarkupsLineNode' object has no attribute 'GetControlPoints'. Did you mean: 'AddControlPoint'?\n", "result": null}
```

### Tool call: run_python_in_slicer

```json
{
  "code": "# Verify line markup node details using correct method names\nnodes = slicer.util.getNodesByClass(\"vtkMRMLMarkupsLineNode\")\nprint(\"\\nAll line nodes in scene:\")\nfor n in nodes:\n    print(f\"  - {n.GetName()} ({n.GetNumberOfControlPoints()} points, length={n.GetLineLengthWorld():.1f} mm)\")\n\n# Check if there's exactly one \"50 mm Test Line\" node\nexact_match = [n for n in slicer.util.getNodesByClass(\"vtkMRMLMarkupsLineNode\") if n.GetName() == \"50 mm Test Line\"]\nprint(f\"\\nFound {len(exact_match)} node(s) named '50 mm Test Line'\")\n\nif len(exact_match) == 1:\n    print(\"\\nSUCCESS: Exactly one line markup node with the requested name was created.\")"
}
```

**Result of run_python_in_slicer:**

```json
{"stdout": "\nAll line nodes in scene:\n  - 50 mm Test Line (2 points, length=50.0 mm)\n\nFound 1 node(s) named '50 mm Test Line'\n\nSUCCESS: Exactly one line markup node with the requested name was created.\n", "stderr": "", "success": true, "error": null, "result": null}
```

## Slicey

The line markup `50 mm Test Line` has been successfully created with:
- **Endpoints**: (0, 0, 0) mm and (30, 40, 0) mm in RAS coordinates
- **Length**: 50.0 mm (as expected from √(30² + 40²))
- **Control points**: 2

Exactly one line markup node with the requested name exists in your scene.
