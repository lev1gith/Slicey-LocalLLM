# Slicey chat - 2026-12-03 16:16:41

## You

Create a Markups point list named `Target Point` with one point at RAS coordinate (5, 10, 15) mm.

### Tool call: run_python_in_slicer

```json
{
  "code": "# Create a markups node for the point list\nmarkupsNode = slicer.mrmlScene.AddNewNodeByClass(\"vtkMRMLMarkupsFiducialNode\", \"Target Point\")\n# Add a single control point at RAS coordinate (5, 10, 15) mm\nmarkupsNode.AddControlPoint([5.0, 10.0, 15.0])\nprint(\"Markup node created:\", markupsNode.GetName(), \"with\", markupsNode.GetNumberOfControlPoints(), \"point(s).\")"
}
```

**Result of run_python_in_slicer:**

```json
{"stdout": "Markup node created: Target Point with 1 point(s).\n", "stderr": "", "success": true, "error": null, "result": null}
```

## Slicey

The `Target Point` markups node has been successfully created with one point at the RAS coordinate **(5, 10, 15)** mm.

Here is a summary of the node:

```python
nodes = slicer.util.getNodesByClass("vtkMRMLMarkupsNode")
print([(n.GetName(), n.GetNumberOfControlPoints()) for n in nodes])
```

This will list all markups nodes to confirm `Target Point` exists.
