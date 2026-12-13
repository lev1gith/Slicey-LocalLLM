# Slicey chat - 2026-12-13 17:18:45

## You

Create an angle markup named `Right Angle Test` with points at RAS coordinates (1, 0, 0), (0, 0, 0), and (0, 1, 0) mm, in that order.

### Tool call: run_python_in_slicer

```json
{
  "code": "# Create angle markup node\nangle = slicer.mrmlScene.AddNewNodeByClass(\"vtkMRMLMarkupsAngleNode\", \"Right Angle Test\")\n\n# Add the three control points in order: (1, 0, 0), (0, 0, 0), (0, 1, 0)\nangle.AddControlPoint([1.0, 0.0, 0.0])\nangle.AddControlPoint([0.0, 0.0, 0.0])\nangle.AddControlPoint([0.0, 1.0, 0.0])\n\n# Verify the node was created correctly\nnodes = slicer.util.getNodesByClass(\"vtkMRMLMarkupsAngleNode\")\nprint(angle.GetName(), angle.GetNumberOfControlPoints())\n\n# Print the points in world coordinates for verification\npts = [0]*3\nfor i in range(3):\n    angle.GetNthControlPointPositionWorld(i, pts)\n    print(f\"Point {i}:\", tuple(pts))"
}
```

**Result of run_python_in_slicer:**

```json
{"stdout": "Right Angle Test 3\nPoint 0: (1.0, 0.0, 0.0)\nPoint 1: (0.0, 0.0, 0.0)\nPoint 2: (0.0, 1.0, 0.0)\n", "stderr": "", "success": true, "error": null, "result": null}
```

## Slicey

Done! The angle markup `Right Angle Test` was created successfully with:

- **Node name:** Right Angle Test
- **Class:** vtkMRMLMarkupsAngleNode  
- **Number of control points:** 3
- **Points (RAS mm):**
  - Point 0: (1.0, 0.0, 0.0)
  - Point 1: (0.0, 0.0, 0.0)
  - Point 2: (0.0, 1.0, 0.0)

This forms a right angle in the XY-plane with the vertex at the origin and arms along the X and Y axes.
