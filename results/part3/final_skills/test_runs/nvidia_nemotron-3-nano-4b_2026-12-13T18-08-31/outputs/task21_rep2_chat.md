# Slicey chat - 2026-12-13 18:56:10

## You

Create an angle markup named `Right Angle Test` with points at RAS coordinates (1, 0, 0), (0, 0, 0), and (0, 1, 0) mm, in that order.

### Tool call: run_python_in_slicer

```json
{
  "code": "pts = slicer.mrmlScene.AddNewNodeByClass(\"vtkMRMLMarkupsAngleNode\", \"Right Angle Test\")\npts.AddControlPoint([1.0, 0.0, 0.0])\npts.AddControlPoint([0.0, 0.0, 0.0])\npts.AddControlPoint([0.0, 1.0, 0.0])\n\nnodes = slicer.util.getNodesByClass(\"vtkMRMLMarkupsAngleNode\")\nprint([(n.GetName(), n.GetClassName(), n.GetNumberOfControlPoints()) for n in nodes])"
}
```

**Result of run_python_in_slicer:**

```json
{"stdout": "[('Right Angle Test', 'vtkMRMLMarkupsAngleNode', 3)]\n", "stderr": "", "success": true, "error": null, "result": null}
```

## Slicey

[('Right Angle Test', 'vtkMRMLMarkupsAngleNode', 3)]
