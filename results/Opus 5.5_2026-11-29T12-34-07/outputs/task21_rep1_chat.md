# Slicey chat - 2026-11-29 12:40:54

## You

Create an angle markup named `Right Angle Test` with points at RAS coordinates (1, 0, 0), (0, 0, 0), and (0, 1, 0) mm, in that order.

### Tool call: run_python_in_slicer

```json
{
  "code": "n = slicer.mrmlScene.AddNewNodeByClass(\"vtkMRMLMarkupsAngleNode\", \"Right Angle Test\")\nfor p in [(1,0,0),(0,0,0),(0,1,0)]:\n    n.AddControlPoint(vtk.vtkVector3d(*p))\nimport math\n__execResult = {\"id\": n.GetID(), \"name\": n.GetName(), \"n\": n.GetNumberOfControlPoints(),\n \"pts\": [n.GetNthControlPointPositionWorld(i) for i in range(3)], \"angle\": n.GetAngleDegrees()}"
}
```
