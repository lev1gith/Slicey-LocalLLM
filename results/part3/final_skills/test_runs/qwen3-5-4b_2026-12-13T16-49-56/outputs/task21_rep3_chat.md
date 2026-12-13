# Slicey chat - 2026-12-13 17:46:35

## You

Create an angle markup named `Right Angle Test` with points at RAS coordinates (1, 0, 0), (0, 0, 0), and (0, 1, 0) mm, in that order.

### Tool call: run_python_in_slicer

```json
{
  "code": "angle = slicer.mrmlScene.AddNewNodeByClass(\"vtkMRMLMarkupsAngleNode\", \"Right Angle Test\")\nangle.AddControlPoint([1.0, 0.0, 0.0])\nangle.AddControlPoint([0.0, 0.0, 0.0])\nangle.AddControlPoint([0.0, 1.0, 0.0])\n\n# Find the angle node and get its angle in degrees\nnodes = slicer.util.getNodesByClass(\"vtkMRMLMarkupsAngleNode\")\nfor n in nodes:\n    if n.GetName() == \"Right Angle Test\":\n        print(n.GetID(), n.GetName(), n.GetNumberOfControlPoints())"
}
```

**Result of run_python_in_slicer:**

```json
{"stdout": "vtkMRMLMarkupsAngleNode1 Right Angle Test 3\n", "stderr": "", "success": true, "error": null, "result": null}
```

### Tool call: run_python_in_slicer

```json
{
  "code": "angle = slicer.util.getNode(\"Right Angle Test\")\nif angle:\n    # Get the three control points in world coordinates\n    p1 = [0]*3; angle.GetNthControlPointPositionWorld(0, p1)\n    p2 = [0]*3; angle.GetNthControlPointPositionWorld(1, p2)\n    p3 = [0]*3; angle.GetNthControlPointPositionWorld(2, p3)\n    \n    print(\"Point 0:\", p1)  # (1, 0, 0)\n    print(\"Point 1:\", p2)  # (0, 0, 0) - vertex\n    print(\"Point 2:\", p3)  # (0, 1, 0)\n    \n    angle_angle = angle.GetAngleDegrees()\n    print(\"Angle degrees:\", angle_angle)\n\nnodes = slicer.util.getNodesByClass(\"vtkMRMLMarkupsAngleNode\")\nprint(\"\\nAll angle nodes:\")\nfor n in nodes:\n    print(n.GetName(), n.GetNumberOfControlPoints())"
}
```

**Result of run_python_in_slicer:**

```json
{"stdout": "Point 0: [1.0, 0.0, 0.0]\nPoint 1: [0, 0, 0]\nPoint 2: [0.0, 1.0, 0.0]\nAngle degrees: 90.0\n\nAll angle nodes:\nRight Angle Test 3\n", "stderr": "", "success": true, "error": null, "result": null}
```

### Tool call: run_python_in_slicer

```json
{
  "code": "nodes = slicer.util.getNodesByClass(\"vtkMRMLMarkupsAngleNode\")\nprint([(n.GetName(), n.GetNumberOfControlPoints()) for n in nodes])"
}
```

**Result of run_python_in_slicer:**

```json
{"stdout": "[('Right Angle Test', 3)]\n", "stderr": "", "success": true, "error": null, "result": null}
```

## Slicey

The angle markup has been created successfully:

- **Node Name:** Right Angle Test
- **Class:** vtkMRMLMarkupsAngleNode
- **Control Points (RAS mm):**
  - Point 0: (1.0, 0.0, 0.0)
  - Point 1: (0.0, 0.0, 0.0) — vertex/origin point
  - Point 2: (0.0, 1.0, 0.0)
- **Angle:** 90.0 degrees

The angle is correctly measured from the first point through the origin to the third point, forming a right angle in the XY plane as expected.
