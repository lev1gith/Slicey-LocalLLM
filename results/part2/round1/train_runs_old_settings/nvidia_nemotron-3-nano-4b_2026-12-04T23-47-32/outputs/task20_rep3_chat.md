# Slicey chat - 2026-12-05 01:54:21

## You

Create a line markup named `50 mm Test Line` with endpoints at RAS coordinates (0, 0, 0) mm and (30, 40, 0) mm.

### Tool call: run_python_in_slicer

```json
{
  "code": "import slicer\n# Check existing line nodes first (optional)\nline_nodes = [n for n in slicer.util.getNodesByClass('vtkMRMLMarkupsLineNode')]\nprint(\"Existing lines:\", [(n.GetName(), n.GetID()) for n in line_nodes])\n\n# Create new line node if none exists with this name\nif not any(n.GetName() == '50 mm Test Line' for n in line_nodes):\n    line = slicer.mrmlScene.AddNewNodeByClass('vtkMRMLMarkupsLineNode', '50 mm Test Line')\n    # Add control points in RAS millimeters\n    line.AddControlPoint([0, 0, 0])\n    line.AddControlPoint([30, 40, 0])\n    \n    print(f\"Created line: {line.GetName()}, ID={line.GetID()}\")\nelse:\n    print(\"Line already exists with name '50 mm Test Line'\")"
}
```

**Result of run_python_in_slicer:**

```json
{"stdout": "Existing lines: []\nCreated line: 50 mm Test Line, ID=vtkMRMLMarkupsLineNode1\n", "stderr": "", "success": true, "error": null, "result": null}
```

## Slicey

[('50 mm Test Line', 'vtkMRMLMarkupsLineNode', 2)]
