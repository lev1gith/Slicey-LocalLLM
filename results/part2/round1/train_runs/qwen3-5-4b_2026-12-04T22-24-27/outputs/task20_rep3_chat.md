# Slicey chat - 2026-12-04 23:35:06

## You

Create a line markup named `50 mm Test Line` with endpoints at RAS coordinates (0, 0, 0) mm and (30, 40, 0) mm.

### Tool call: run_python_in_slicer

```json
{
  "code": "import slicer\n\n# Create line markup node (if not exists)\nfound = [n for n in slicer.util.getNodesByClass('vtkMRMLMarkupsLineNode') if n.GetName() == '50 mm Test Line']\nline = found[0] if found else slicer.mrmlScene.AddNewNodeByClass('vtkMRMLMarkupsLineNode', '50 mm Test Line')\n\n# Add control points at RAS coordinates (0, 0, 0) and (30, 40, 0)\nline.AddControlPoint([0.0, 0.0, 0.0])\nline.AddControlPoint([30.0, 40.0, 0.0])\n\n# Print confirmation\nprint(line.GetName(), line.GetClassName())\npoints = [0]*3\np1 = [0]*3\np2 = [0]*3\nline.GetNthControlPointPositionWorld(0, p1)\nline.GetNthControlPointPositionWorld(1, p2)\nprint('Control point 1:', p1)\nprint('Control point 2:', p2)\nlength = line.GetLineLengthWorld()\nprint('Line length (mm):', length)\n\n# List all line markups to confirm exactly one exists\nall_lines = slicer.util.getNodesByClass('vtkMRMLMarkupsLineNode')\nprint('\\nAll line markups in scene:')\nfor n in all_lines:\n    print(f\"  {n.GetName()}: {n.GetNumberOfControlPoints()} points\")"
}
```

**Result of run_python_in_slicer:**

```json
{"stdout": "50 mm Test Line vtkMRMLMarkupsLineNode\nControl point 1: [0, 0, 0]\nControl point 2: [30.0, 40.0, 0.0]\nLine length (mm): 50.0\n\nAll line markups in scene:\n  50 mm Test Line: 2 points\n", "stderr": "", "success": true, "error": null, "result": null}
```

## Slicey

The line markup was created successfully:

| Property | Value |
|----------|-------|
| **Name** | `50 mm Test Line` |
| **Class** | `vtkMRMLMarkupsLineNode` |
| **Control points** | 2 |
| **Point 1 (RAS)** | `[0, 0, 0]` mm |
| **Point 2 (RAS)** | `[30.0, 40.0, 0.0]` mm |
| **Length** | `50.0` mm |

The line length is correctly calculated as the hypotenuse: √(30² + 40²) = 50 mm.
