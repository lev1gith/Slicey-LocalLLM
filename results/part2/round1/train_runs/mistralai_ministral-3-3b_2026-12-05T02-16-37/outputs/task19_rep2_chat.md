# Slicey chat - 2026-12-05 03:09:50

## You

Create a Markups point list named `Target Point` with one point at RAS coordinate (5, 10, 15) mm.

### Tool call: run_python_in_slicer

```json
{
  "code": "# Create a markups point list named 'Target Point' with one point at RAS coordinate (5, 10, 15) mm\npoints = slicer.mrmlScene.AddNewNodeByClass(\"vtkMRMLMarkupsFiducialNode\", \"Target Point\")\npoints.AddControlPoint([5.0, 10.0, 15.0])\nprint(points.GetName(), points.GetNumberOfControlPoints())"
}
```

**Result of run_python_in_slicer:**

```json
{"stdout": "Target Point 1\n", "stderr": "", "success": true, "error": null, "result": null}
```

## Slicey

The `Target Point` markups point list has been created with one control point at the RAS coordinate **(5, 10, 15)** mm.

Here is a summary of the node:
- **Name:** Target Point
- **Number of Control Points:** 1

Would you like to visualize this in the Slicer scene or perform any additional actions?
