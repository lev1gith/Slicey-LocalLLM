# Slicey chat - 2026-12-13 18:20:12

## You

Create an angle markup named `Right Angle Test` with points at RAS coordinates (1, 0, 0), (0, 0, 0), and (0, 1, 0) mm, in that order.

### Tool call: run_python_in_slicer

```json
{
  "code": "pts = slicer.mrmlScene.AddNewNodeByClass(\"vtkMRMLMarkupsAngleNode\", \"Right Angle Test\")\npts.AddControlPoint([1.0, 0.0, 0.0])\npts.AddControlPoint([0.0, 0.0, 0.0])\npts.AddControlPoint([0.0, 1.0, 0.0])\nprint(pts.GetID(), pts.GetName(), pts.GetNumberOfControlPoints())"
}
```

**Result of run_python_in_slicer:**

```json
{"stdout": "vtkMRMLMarkupsAngleNode1 Right Angle Test 3\n", "stderr": "", "success": true, "error": null, "result": null}
```

## Slicey

vtkMRMLMarkupsAngleNode1 Right Angle Test 3
