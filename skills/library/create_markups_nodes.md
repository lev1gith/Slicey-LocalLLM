---
description: Use when the user wants a markup created at given RAS coordinates: a line markup with a name and two endpoints at RAS coordinates in mm, a point list, an open or closed curve, loop, angle, plane or ROI box; wants a markup's length, angle or size measured, or wants control points labeled, renamed or locked
category: measure
sources: 19, 20, 23
---
Create each markup once with `slicer.mrmlScene.AddNewNodeByClass(className, name)`. It adds the node to the scene, names it and returns it. Add points with `AddControlPoint([x, y, z])`, in RAS millimeters. Print a `CREATED` line right after creating a node. Once that line is in a result, the node exists, also if a later line failed: get it with `slicer.util.getNode(name)` and never create it again.

| Markup | Class name |
|---|---|
| Point list (fiducials) | `vtkMRMLMarkupsFiducialNode` |
| Line (2 points) | `vtkMRMLMarkupsLineNode` |
| Curve (the normal, open curve) | `vtkMRMLMarkupsCurveNode` |
| Closed curve, only when the user says closed or loop | `vtkMRMLMarkupsClosedCurveNode` |
| Angle (3 points) | `vtkMRMLMarkupsAngleNode` |
| Plane | `vtkMRMLMarkupsPlaneNode` |
| ROI box | `vtkMRMLMarkupsROINode` |

Each measurement exists only on its own class. `GetLineLengthWorld()` is only on a line, `GetCurveLengthWorld()` only on a curve, and `GetAngleDegrees()` only on an angle. A point list has no length.

A curve is a smooth spline by default. For straight segments between the points (curve type linear) call `curve.SetCurveTypeToLinear()` before measuring; the length depends on it. "Linear" is a curve type, not a closed curve: a curve stays `vtkMRMLMarkupsCurveNode` unless the user says closed or loop.

A plane is set with `plane.SetOrigin([x, y, z])` and `plane.SetNormal([nx, ny, nz])`.

Control point labels: `node.SetNthControlPointLabel(i, 'Name')` and `node.GetNthControlPointLabel(i)`; `AddControlPoint([x, y, z], 'Name')` adds a labeled point. `node.SetLocked(True)` locks the whole markup against moving.

An ROI has no control points. Set it with `roi.SetCenter(x, y, z)` and `roi.SetSize(sx, sy, sz)`, where sizes are full edge lengths in mm. `roi.GetSize()` returns a tuple. To read the center, use `c = [0]*3` and then `roi.GetCenter(c)`.

These do NOT exist: `slicer.util.CreateLineMarkup`, `slicer.mrmlMarkupsLineNode`, `slicer.modules.markups.createLineMarkup`, `slicer.util.addNodeToScene`, `slicer.util.CreateROINode`, `vtkMRMLLineMarkupNode`, `node.AddPoint`, `node.CreateControlPoint`, `node.SetTitle`. Don't subclass node classes. For a box, use `vtkMRMLMarkupsROINode`, not `vtkMRMLAnnotationROINode`.

```python
pts = slicer.mrmlScene.AddNewNodeByClass("vtkMRMLMarkupsFiducialNode", "MyPoints")
print("CREATED", pts.GetName())
pts.AddControlPoint([1.0, 2.0, 3.0], 'MyLabel')     # position and the label of the point (leave the label out for the default name)
p = [0]*3
pts.GetNthControlPointPositionWorld(0, p)
print(pts.GetID(), pts.GetName(), pts.GetNumberOfControlPoints(), p)

line = slicer.mrmlScene.AddNewNodeByClass("vtkMRMLMarkupsLineNode", "MyLine")
print("CREATED", line.GetName())
line.AddControlPoint([1.0, 2.0, 3.0])
line.AddControlPoint([7.0, 8.0, 9.0])
print(line.GetName(), line.GetNumberOfControlPoints(), line.GetLineLengthWorld())

curve = slicer.mrmlScene.AddNewNodeByClass("vtkMRMLMarkupsCurveNode", "MyCurve")
print("CREATED", curve.GetName())
curve.SetCurveTypeToLinear()   # only if the user asks for curve type linear (straight segments)
for p in [[0.0, 0.0, 0.0], [5.0, 0.0, 0.0], [5.0, 5.0, 0.0]]:
    curve.AddControlPoint(p)
print(curve.GetClassName(), curve.GetNumberOfControlPoints(), curve.GetCurveLengthWorld())

roi = slicer.mrmlScene.AddNewNodeByClass("vtkMRMLMarkupsROINode", "MyROI")
roi.SetCenter(1, 2, 3)
roi.SetSize(12, 16, 24)
print(roi.GetID(), list(roi.GetSize()))
```

When the printed points or sizes match what the user asked for, the task is finished: reply.
