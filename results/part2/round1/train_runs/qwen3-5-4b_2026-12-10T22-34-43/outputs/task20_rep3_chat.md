# Slicey chat - 2026-12-10 23:43:03

## You

Create a line markup named `50 mm Test Line` with endpoints at RAS coordinates (0, 0, 0) mm and (30, 40, 0) mm.

### Tool call: run_python_in_slicer

```json
{
  "code": "# Create a line markup node named \"50 mm Test Line\" with endpoints at RAS coordinates (0, 0, 0) and (30, 40, 0)\n\nline = slicer.mrmlScene.AddNewNodeByClass(\"vtkMRMLMarkupsLineNode\", \"50 mm Test Line\")\nline.AddControlPoint([0.0, 0.0, 0.0])\nline.AddControlPoint([30.0, 40.0, 0.0])\n\n# Get the line node to verify it was created correctly\nnodes = slicer.util.getNodesByClass(\"vtkMRMLMarkupsLineNode\")\nfor n in nodes:\n    if \"50 mm Test Line\" in n.GetName():\n        print(f\"Line name: {n.GetName()}\")\n        print(f\"Number of control points: {n.GetNumberOfControlPoints()}\")\n        \n        # Get the positions of both control points\n        pos1 = [0]*3\n        pos2 = [0]*3\n        n.GetNthControlPointPositionWorld(0, pos1)\n        n.GetNthControlPointPositionWorld(1, pos2)\n        print(f\"Endpoint 1 (RAS mm): {pos1}\")\n        print(f\"Endpoint 2 (RAS mm): {pos2}\")\n        \n        # Get the line length in world coordinates\n        length = n.GetLineLengthWorld()\n        print(f\"Line length (mm): {length}\")\n        \n# Find and print just the created node info\nfor n in nodes:\n    if \"50 mm Test Line\" in n.GetName():\n        print(\"\\n--- Created Node Info ---\")\n        print(f\"Node name: {n.GetName()}\")\n        print(f\"Node class: {n.GetClassName()}\")\n        print(f\"Control points: {n.GetNumberOfControlPoints()}\")"
}
```

**Result of run_python_in_slicer:**

```json
{"stdout": "Line name: 50 mm Test Line\nNumber of control points: 2\nEndpoint 1 (RAS mm): [0, 0, 0]\nEndpoint 2 (RAS mm): [30.0, 40.0, 0.0]\nLine length (mm): 50.0\n\n--- Created Node Info ---\nNode name: 50 mm Test Line\nNode class: vtkMRMLMarkupsLineNode\nControl points: 2\n", "stderr": "", "success": true, "error": null, "result": null}
```

## Slicey

Successfully created the line markup `50 mm Test Line` in Slicer:

| Property | Value |
|----------|-------|
| **Node Name** | 50 mm Test Line |
| **Class** | vtkMRMLMarkupsLineNode |
| **Control Points** | 2 endpoints |
| **Endpoint 1 (RAS)** | [0, 0, 0] mm |
| **Endpoint 2 (RAS)** | [30, 40, 0] mm |
| **Length** | 50.0 mm |

The line length of 50 mm matches the name (√(30² + 40²) = √900 + √1600 = √2500 = 50). The line markup is now available in your Slicer scene and can be used for annotation or measurement.
