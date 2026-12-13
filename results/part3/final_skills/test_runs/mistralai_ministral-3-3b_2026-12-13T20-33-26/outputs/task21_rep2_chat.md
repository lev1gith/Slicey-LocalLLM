# Slicey chat - 2026-12-13 21:12:06

## You

Create an angle markup named `Right Angle Test` with points at RAS coordinates (1, 0, 0), (0, 0, 0), and (0, 1, 0) mm, in that order.

### Tool call: run_python_in_slicer

```json
{
  "code": "angle_markup = slicer.mrmlScene.AddNewNodeByClass(\"vtkMRMLMarkupsAngleNode\", \"Right Angle Test\")\nangle_markup.AddControlPoint([1.0, 0.0, 0.0])\nangle_markup.AddControlPoint([0.0, 0.0, 0.0])\nangle_markup.AddControlPoint([0.0, 1.0, 0.0])"
}
```

**Result of run_python_in_slicer:**

```json
{"stdout": "", "stderr": "", "success": true, "error": null, "result": null}
```

### Tool call: run_python_in_slicer

```json
{
  "code": "# Verify the angle markup was created correctly\nnodes = slicer.util.getNodesByClass(\"vtkMRMLMarkupsAngleNode\")\nprint([(n.GetName(), n.GetNumberOfControlPoints()) for n in nodes])"
}
```

**Result of run_python_in_slicer:**

```json
{"stdout": "[('Right Angle Test', 3)]\n", "stderr": "", "success": true, "error": null, "result": null}
```

## Slicey

The angle markup named `Right Angle Test` has been successfully created with the points at RAS coordinates (1, 0, 0), (0, 0, 0), and (0, 1, 0) mm.

Here is a summary of its properties:
- **Name:** Right Angle Test
- **Number of Control Points:** 3
