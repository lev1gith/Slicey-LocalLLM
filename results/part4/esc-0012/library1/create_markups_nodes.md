---
description: Use when the user wants a markup (point list, line, curve, angle, plane or ROI box) created at given RAS coordinates, or wants a markup's length, angle or size measured
category: measure
sources: 19, 20, 23
---
Create each markup once with `slicer.mrmlScene.AddNewNodeByClass(className, name)`. It adds the node to the scene, names it and returns it. Add points with `AddControlPoint([x, y, z])`, in RAS millimeters. If a script fails after the node was created, the node still exists. Find it with `slicer.util.getNodesByClass(className)` and match it by name. Don't run the creating script again.

| Markup | Class name |
|---|---|
| Point list (fiducials) | `vtkMRMLMarkupsFiducialNode` |
| Line (2 points) | `vtkMRMLMarkupsLineNode` |
| Curve | `vtkMRMLMarkupsCurveNode` |
| Angle (3 points) | `vtkMRMLMarkupsAngleNode` |
| Plane | `vtkMRMLMarkupsPlaneNode` |
| ROI box | `vtkMRMLMarkupsROINode` |

Each measurement exists only on its own class. `GetLineLengthWorld()` is only on a line, `GetCurveLengthWorld()` only on a curve, and `GetAngleDegrees()` only on an angle. A point list has no length.

An ROI has no control points. Set it with `roi.SetCenter(x, y, z)` and `roi.SetSize(sx, sy, sz)`, where sizes are full edge lengths in mm. `roi.GetSize()` returns a tuple. To read the center, use `c = [0]*3` and then `roi.GetCenter(c)`.

These do NOT exist: `slicer.util.CreateLineMarkup`, `slicer.mrmlMarkupsLineNode`, `slicer.modules.markups.createLineMarkup`, `slicer.util.addNodeToScene`, `slicer.util.CreateROINode`, `vtkMRMLLineMarkupNode`, `node.AddPoint`, `node.CreateControlPoint`, `node.SetTitle`. `from vtk import vtkMRML...` always fails. Don't subclass node classes. For a box, use `vtkMRMLMarkupsROINode`, not `vtkMRMLAnnotationROINode`.

```python
pts = slicer.mrmlScene.AddNewNodeByClass("vtkMRMLMarkupsFiducialNode", "MyPoints")
pts.AddControlPoint([1.0, 2.0, 3.0])
p = [0]*3
pts.GetNthControlPointPositionWorld(0, p)
print(pts.GetID(), pts.GetName(), pts.GetNumberOfControlPoints(), p)

line = slicer.mrmlScene.AddNewNodeByClass("vtkMRMLMarkupsLineNode", "MyLine")
line.AddControlPoint([1.0, 2.0, 3.0])
line.AddControlPoint([7.0, 8.0, 9.0])
print(line.GetName(), line.GetNumberOfControlPoints(), line.GetLineLengthWorld())

roi = slicer.mrmlScene.AddNewNodeByClass("vtkMRMLMarkupsROINode", "MyROI")
roi.SetCenter(1, 2, 3)
roi.SetSize(12, 16, 24)
print(roi.GetID(), list(roi.GetSize()))
```

Before replying, confirm that exactly one node of that class has the name the user asked for. Also confirm that the printed points or sizes match what the user asked for.
