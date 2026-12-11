# Slicey chat - 2026-12-11 15:00:39

## You

Create a Markups point list named `Target Point` with one point at RAS coordinate (5, 10, 15) mm.

### Tool call: run_python_in_slicer

```json
{
  "code": "pts = slicer.mrmlScene.AddNewNodeByClass(\"vtkMRMLMarkupsFiducialNode\", \"Target Point\")\npts.AddControlPoint([5.0, 10.0, 15.0])\nprint(pts.GetName(), pts.GetNumberOfControlPoints())"
}
```

**Result of run_python_in_slicer:**

```json
{"stdout": "Target Point 1\n", "stderr": "", "success": true, "error": null, "result": null}
```

## Slicey

The `Target Point` markups node was created successfully with one point at the RAS coordinate (5, 10, 15) mm.

Here is a summary of the node:

```python
nodes = slicer.util.getNodesByClass("vtkMRMLMarkupsNode")
print([(n.GetName(), n.GetNumberOfControlPoints()) for n in nodes])
```

This will confirm that exactly one markups node named `Target Point` exists with one control point.
