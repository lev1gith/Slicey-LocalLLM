# Slicey chat - 2026-12-02 18:06:35

## You

Create a line markup named `50 mm Test Line` with endpoints at RAS coordinates (0, 0, 0) mm and (30, 40, 0) mm.

### Tool call: run_python_in_slicer

```json
{
  "code": "line = slicer.mrmlScene.AddNewNodeByClass(\"vtkMRMLMarkupsLineNode\", \"50 mm Test Line\")\nline.AddControlPoint([0, 0, 0])\nline.AddControlPoint([30, 40, 0])\n\n# Verify the node was created correctly\np1 = [0]*3; line.GetNthControlPointPositionWorld(0, p1)\np2 = [0]*3; line.GetNthControlPointPositionWorld(1, p2)\nlength = line.GetLineLengthWorld()\n\nprint(f\"Node ID: {line.GetID()}\")\nprint(f\"Node Name: {line.GetName()}\")\nprint(f\"Number of control points: {line.GetNumberOfControlPoints()}\")\nprint(f\"Endpoint 1 (RAS): {p1}\")\nprint(f\"Endpoint 2 (RAS): {p2}\")\nprint(f\"Line length (mm): {length}\")\n\n# Check that exactly one line node exists with this name\nnodes = slicer.util.getNodesByClass(\"vtkMRMLMarkupsLineNode\")\nline_names = [n.GetName() for n in nodes]\nprint(f\"All line markup names: {line_names}\")"
}
```

**Result of run_python_in_slicer:**

```json
{"stdout": "Node ID: vtkMRMLMarkupsLineNode1\nNode Name: 50 mm Test Line\nNumber of control points: 2\nEndpoint 1 (RAS): [0, 0, 0]\nEndpoint 2 (RAS): [30.0, 40.0, 0.0]\nLine length (mm): 50.0\nAll line markup names: ['50 mm Test Line']\n", "stderr": "", "success": true, "error": null, "result": null}
```

## Slicey

The line markup has been created successfully:

- **Name**: `50 mm Test Line`
- **Node ID**: `vtkMRMLMarkupsLineNode1`
- **Control points**: 2 endpoints at RAS coordinates (0, 0, 0) and (30, 40, 0)
- **Length**: 50.0 mm (calculated as √(30² + 40²))

The line markup is now available in your Slicer scene for use with fiducial tools or measurement operations.
