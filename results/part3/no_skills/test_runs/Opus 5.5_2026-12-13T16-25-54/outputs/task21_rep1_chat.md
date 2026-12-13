# Slicey chat - 2026-12-13 16:26:29

## You

Create an angle markup named `Right Angle Test` with points at RAS coordinates (1, 0, 0), (0, 0, 0), and (0, 1, 0) mm, in that order.

### Tool call: run_python_in_slicer

```json
{
  "code": "n = slicer.mrmlScene.AddNewNodeByClass(\"vtkMRMLMarkupsAngleNode\", \"Right Angle Test\")\nfor p in [(1,0,0),(0,0,0),(0,1,0)]:\n    n.AddControlPoint(vtk.vtkVector3d(*p))\npts=[n.GetNthControlPointPositionVector(i) for i in range(n.GetNumberOfControlPoints())]\n__execResult={\"id\":n.GetID(),\"name\":n.GetName(),\"pts\":[list(p) for p in pts],\"angle\":n.GetAngleDegrees()}"
}
```

**Result of run_python_in_slicer:**

```json
{"stdout": "", "stderr": "", "success": true, "error": null, "result": {"id": "vtkMRMLMarkupsAngleNode1", "name": "Right Angle Test", "pts": [[1.0, 0.0, 0.0], [0.0, 0.0, 0.0], [0.0, 1.0, 0.0]], "angle": 90.0}}
```

## Slicey

I created an angle markup named **Right Angle Test** (`vtkMRMLMarkupsAngleNode1`) in your current scene. Its points are at these RAS coordinates, in this order:

1. (1, 0, 0) mm
2. (0, 0, 0) mm, the vertex
3. (0, 1, 0) mm

Slicer measures the angle as **90.0°**, as expected.
