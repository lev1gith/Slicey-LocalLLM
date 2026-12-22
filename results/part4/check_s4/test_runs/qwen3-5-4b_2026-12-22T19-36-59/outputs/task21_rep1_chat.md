# Slicey chat - 2026-12-22 19:42:39

## You

Create an angle markup named `Right Angle Test` with points at RAS coordinates (1, 0, 0), (0, 0, 0), and (0, 1, 0) mm, in that order.

### Tool call: run_python_in_slicer

```json
{
  "code": "angle = slicer.mrmlScene.AddNewNodeByClass(\"vtkMRMLMarkupsAngleNode\", \"Right Angle Test\")\nangle.AddControlPoint([1, 0, 0])\nangle.AddControlPoint([0, 0, 0])\nangle.AddControlPoint([0, 1, 0])\nprint(angle.GetName(), angle.GetNumberOfControlPoints())\n\npts = slicer.util.getNodesByClass(\"vtkMRMLMarkupsAngleNode\")\nfor p in pts:\n    if p.GetName() == \"Right Angle Test\":\n        print(p.GetName(), p.GetClassName(), p.GetNumberOfControlPoints())"
}
```

**Result of run_python_in_slicer:**

```json
{"stdout": "Right Angle Test 3\nRight Angle Test vtkMRMLMarkupsAngleNode 3\n", "stderr": "", "success": true, "error": null, "result": null}
```

## Slicey

Angle markup `Right Angle Test` has been created successfully in Slicer with:
- **Name:** Right Angle Test
- **Class:** vtkMRMLMarkupsAngleNode
- **Points (RAS mm):** (1, 0, 0), (0, 0, 0), and (0, 1, 0)

The angle is formed at the origin point (0, 0, 0), which serves as the vertex between points A (1, 0, 0) and B (0, 1, 0).
