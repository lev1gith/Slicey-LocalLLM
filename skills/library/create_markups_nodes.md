---
description: Use when the user wants a markup (point list, line, curve, angle, plane or ROI box) created at given RAS coordinates, or wants a markup's length, angle or size measured
category: measure
sources: 19, 20, 23
---
Create each markup with `slicer.mrmlScene.AddNewNodeByClass(className, name)`. This one call adds the node to the scene, names it and returns it. Add points with `AddControlPoint([x, y, z])`. Coordinates are RAS, in mm.

| Markup | Class name |
|---|---|
| Point list (fiducials) | `vtkMRMLMarkupsFiducialNode` |
| Line (2 points) | `vtkMRMLMarkupsLineNode` |
| Curve | `vtkMRMLMarkupsCurveNode` |
| Angle (3 points) | `vtkMRMLMarkupsAngleNode` |
| Plane | `vtkMRMLMarkupsPlaneNode` |
| ROI box | `vtkMRMLMarkupsROINode` |

These do NOT exist: `slicer.mrkl`, `slicer.ROI`, `slicer.roiMarkup`, `slicer.Point3d`, `slicer.markers`, `slicer.modules.markups.createLineMarkup`, `slicer.util.addNodeToScene`, `slicer.util.CreateROINode`, `slicer.util.createROIMarker`, `vtkMRMLLineMarkupNode`, `node.AddPoint`, `node.SetTitle`. MRML classes are not part of `vtk`, so `from vtk import vtkMRML...` always fails. For a box, use `vtkMRMLMarkupsROINode`. Do not use the old `vtkMRMLROINode` or `vtkMRMLAnnotationROINode`.

You don't add control points to an ROI. Set its position with `roi.SetCenter(x, y, z)` and its size with `roi.SetSize(sx, sy, sz)`. The size is the full edge length in mm, not half of it. `roi.GetSize()` takes no argument and returns a tuple. Read the center with `c = [0]*3; roi.GetCenter(c)`.

```python
line = slicer.mrmlScene.AddNewNodeByClass("vtkMRMLMarkupsLineNode", "MyLine")
line.AddControlPoint([1.0, 2.0, 3.0])
line.AddControlPoint([7.0, 8.0, 9.0])
p = [0]*3; line.GetNthControlPointPositionWorld(1, p)
print(line.GetID(), line.GetName(), line.GetNumberOfControlPoints(), p, line.GetLineLengthWorld())

roi = slicer.mrmlScene.AddNewNodeByClass("vtkMRMLMarkupsROINode", "MyROI")
roi.SetCenter(1, 2, 3)
roi.SetSize(12, 16, 24)
c = [0]*3; roi.GetCenter(c)
print(roi.GetID(), c, list(roi.GetSize()))
```

For other measurements, use `curve.GetCurveLengthWorld()` and `angle.GetAngleDegrees()`.

If a script fails after `AddNewNodeByClass` has run, the node is already in the scene. Do not run the whole script again, or you get a duplicate. Find the node with `slicer.util.getNodesByClass(className)`, pick it by name and carry on. Before replying, make sure exactly one node of that class has the name the user asked for, and that the points or values you read back match the request.
