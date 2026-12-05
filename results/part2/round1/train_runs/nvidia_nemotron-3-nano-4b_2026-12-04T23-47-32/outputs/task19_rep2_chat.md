# Slicey chat - 2026-12-05 01:01:01

## You

Create a Markups point list named `Target Point` with one point at RAS coordinate (5, 10, 15) mm.

### Tool call: run_python_in_slicer

```json
{
  "code": "pts = slicer.mrmlScene.AddNewNodeByClass(\"vtkMRMLMarkupsFiducialNode\",\"Target Point\")\npts.AddControlPoint([5,10,15])\nprint(pts.GetName(), pts.GetClassName(), pts.GetNumberOfControlPoints())"
}
```

**Result of run_python_in_slicer:**

```json
{"stdout": "Target Point vtkMRMLMarkupsFiducialNode 1\n", "stderr": "", "success": true, "error": null, "result": null}
```

## Slicey

Target Point vtkMRMLMarkupsFiducialNode 1
