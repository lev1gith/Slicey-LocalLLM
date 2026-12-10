# Slicey chat - 2026-12-04 23:34:36

## You

Create a Markups point list named `Target Point` with one point at RAS coordinate (5, 10, 15) mm.

### Tool call: run_python_in_slicer

```json
{
  "code": "# Create markups fiducial node for point list\npts = slicer.mrmlScene.AddNewNodeByClass(\"vtkMRMLMarkupsFiducialNode\", \"Target Point\")\npts.AddControlPoint([5.0, 10.0, 15.0])\n\n# Verify the creation\nprint(f\"Node name: {pts.GetName()}\")\nprint(f\"Number of control points: {pts.GetNumberOfControlPoints()}\")\n\n# Get and print the first point's world coordinates\np = [0.0] * 3\npts.GetNthControlPointPositionWorld(0, p)\nprint(f\"First point position (RAS mm): {p}\")\n\n# List all fiducial nodes to confirm\nnodes = slicer.util.getNodesByClass(\"vtkMRMLMarkupsFiducialNode\")\nprint(\"\\nAll fiducial nodes:\")\nfor n in nodes:\n    print(f\"  - Name: {n.GetName()}, Class: {n.GetClassName()}, Points: {n.GetNumberOfControlPoints()}\")"
}
```

**Result of run_python_in_slicer:**

```json
{"stdout": "Node name: Target Point\nNumber of control points: 1\nFirst point position (RAS mm): [5.0, 10.0, 15.0]\n\nAll fiducial nodes:\n  - Name: Target Point, Class: vtkMRMLMarkupsFiducialNode, Points: 1\n", "stderr": "", "success": true, "error": null, "result": null}
```

## Slicey

Done! Created the markups point list "Target Point" with one fiducial point at RAS coordinates (5, 10, 15) mm in your Slicer scene.
