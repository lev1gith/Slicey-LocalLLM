# Slicey chat - 2026-12-03 17:19:54

## You

Create a Markups point list named `Target Point` with one point at RAS coordinate (5, 10, 15) mm.

### Tool call: run_python_in_slicer

```json
{
  "code": "# Create a markups node for the point list\nmarkupsNode = slicer.mrmlScene.AddNewNodeByClass(\"vtkMRMLMarkupsFiducialNode\", \"Target Point\")\n# Add a single control point at RAS coordinate (5, 10, 15) mm\nmarkupsNode.AddControlPoint([5.0, 10.0, 15.0])\nprint(markupsNode.GetID(), markupsNode.GetName(), markupsNode.GetNumberOfControlPoints())"
}
```

**Result of run_python_in_slicer:**

```json
{"stdout": "vtkMRMLMarkupsFiducialNode1 Target Point 1\n", "stderr": "", "success": true, "error": null, "result": null}
```

## Slicey

The `Target Point` markups node has been created with one point at the RAS coordinate **(5, 10, 15)** mm.

Here is a summary of the node:
- **ID**: `vtkMRMLMarkupsFiducialNode1`
- **Name**: `Target Point`
- **Number of control points**: `1`
