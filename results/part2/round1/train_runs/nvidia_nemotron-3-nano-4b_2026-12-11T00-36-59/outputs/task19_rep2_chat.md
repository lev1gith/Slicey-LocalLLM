# Slicey chat - 2026-12-11 01:52:50

## You

Create a Markups point list named `Target Point` with one point at RAS coordinate (5, 10, 15) mm.

### Tool call: run_python_in_slicer

```json
{
  "code": "import slicer\npts = slicer.mrmlScene.AddNewNodeByClass(\"vtkMRMLMarkupsFiducialNode\", \"Target Point\")\npts.AddControlPoint([5, 10, 15])\nnodes = slicer.util.getNodesByClass(\"vtkMRMLMarkupsNode\")\nprint([(n.GetName(), n.GetClassName(), n.GetNumberOfControlPoints()) for n in nodes])"
}
```

**Result of run_python_in_slicer:**

```json
{"stdout": "[('Target Point', 'vtkMRMLMarkupsFiducialNode', 1)]\n", "stderr": "", "success": true, "error": null, "result": null}
```

## Slicey

[('Target Point', 'vtkMRMLMarkupsFiducialNode', 1)]
