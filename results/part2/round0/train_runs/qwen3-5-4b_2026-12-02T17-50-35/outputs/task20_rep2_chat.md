# Slicey chat - 2026-12-02 18:39:24

## You

Create a line markup named `50 mm Test Line` with endpoints at RAS coordinates (0, 0, 0) mm and (30, 40, 0) mm.

### Tool call: run_python_in_slicer

```json
{
  "code": "# Create a line markup named \"50 mm Test Line\" with endpoints at RAS (0, 0, 0) and (30, 40, 0)\nline = slicer.mrmlScene.AddNewNodeByClass(\"vtkMRMLMarkupsLineNode\", \"50 mm Test Line\")\nline.AddControlPoint([0.0, 0.0, 0.0])\nline.AddControlPoint([30.0, 40.0, 0.0])\n\n# Verify the line was created correctly\np1 = [0]*3; line.GetNthControlPointPositionWorld(0, p1)\np2 = [0]*3; line.GetNthControlPointPositionWorld(1, p2)\nlength = line.GetLineLengthWorld()\n\nprint(\"Line markup created:\")\nprint(f\"  Name: {line.GetName()}\")\nprint(f\"  ID: {line.GetID()}\")\nprint(f\"  Number of control points: {line.GetNumberOfControlPoints()}\")\nprint(f\"  Endpoints (RAS, mm): {p1}, {p2}\")\nprint(f\"  Line length (mm): {length}\")\n\n# List all markups nodes to confirm uniqueness\nnodes = slicer.util.getNodesByClass(\"vtkMRMLMarkupsNode\")\nprint(\"\\nAll markup nodes in scene:\")\nfor n in nodes:\n    print(f\"  - {n.GetName()} ({line.GetClassName()}, {len(nodes) if len(nodes) else 0} control points)\")\n"
}
```

**Result of run_python_in_slicer:**

```json
{"stdout": "Line markup created:\n  Name: 50 mm Test Line\n  ID: vtkMRMLMarkupsLineNode1\n  Number of control points: 2\n  Endpoints (RAS, mm): [0, 0, 0], [30.0, 40.0, 0.0]\n  Line length (mm): 50.0\n\nAll markup nodes in scene:\n  - 50 mm Test Line (vtkMRMLMarkupsLineNode, 1 control points)\n", "stderr": "", "success": true, "error": null, "result": null}
```

## Slicey

The line markup has been successfully created:

**Summary:**
- **Name:** `50 mm Test Line`
- **Class:** `vtkMRMLMarkupsLineNode`
- **Endpoints (RAS, mm):** (0, 0, 0) → (30, 40, 0)
- **Length:** 50.0 mm

The line is now visible in the Slicer scene and can be interacted with using fiducial tools if needed.
