---
description: Use when the user wants a measurement from markups, landmarks or fiducials written to a file or a table: the length of a line or curve, the area enclosed by a closed curve, the distance of a point from a plane, which two landmarks are farthest from each other and how far apart they are, the centroid (average position) of the points, or the control points (labels and coordinates) exported to a table node
category: measure
sources: 180, 181, 182, 183, 187, 188, 189
---
Load or create the markups in a first script of its own: `pts = slicer.util.loadMarkups(path)`, `pts.SetName('MyPoints')`, `print('LOADED', pts.GetName())` (creating: recipe `create_markups_nodes`). Then measure in a second script that starts with `getNode`. Copy the lines below as they are and delete the measurements that were not asked for; do not write your own loops.

```python
# script 2: send after the first script's result
import numpy as np
pts = slicer.util.getNode('MyPoints')
P = np.array([pts.GetNthControlPointPosition(i) for i in range(pts.GetNumberOfControlPoints())])   # all positions, RAS

centroid = P.mean(axis=0)                                        # average position
c = slicer.mrmlScene.AddNewNodeByClass('vtkMRMLMarkupsFiducialNode', 'MyCentroid')
c.AddControlPoint(centroid)

D = np.linalg.norm(P[:, None, :] - P[None, :, :], axis=2)        # distance of every point from every other point
i, j = np.unravel_index(D.argmax(), D.shape)                     # the two farthest points are number i and j ...
far = float(D[i, j])                                             # ... and this is their distance in mm

curve = slicer.mrmlScene.AddNewNodeByClass('vtkMRMLMarkupsCurveNode', 'MyCurve')   # curve through the points, in order. Keep vtkMRMLMarkupsCurveNode (open curve); a closed curve only if the user says closed
for p in P:
    curve.AddControlPoint(p)
length = curve.GetCurveLengthWorld()                             # also for a closed curve; a line: line.GetMeasurement('length').GetValue()

tbl = slicer.mrmlScene.AddNewNodeByClass('vtkMRMLTableNode', 'MyTable')           # control points into a table node
slicer.modules.markups.logic().ExportControlPointsToTable(pts, tbl)

with open(r'C:\data\out\result.txt', 'w') as f:
    f.write(str(length))
print('DONE centroid', centroid, 'largest distance', far, 'curve length', length, 'table rows', tbl.GetNumberOfRows())
```

**Area of a closed curve** (`vtkMRMLMarkupsClosedCurveNode`; call `SetCurveTypeToLinear()` for straight edges):

```python
curve = slicer.util.getNode('MyClosedCurve')
area = curve.GetMeasurement('area')
area.SetEnabled(True)
curve.UpdateAllMeasurements()
print('DONE area mm2', area.GetValue())
```

**Distance of a point from a plane** (`vtkMRMLMarkupsPlaneNode`):

```python
# script 1 when the plane and the point must be created (slicer.mrmlScene.AddNewNodeByClass; slicer.util has no such function)
plane = slicer.mrmlScene.AddNewNodeByClass('vtkMRMLMarkupsPlaneNode', 'MyPlane')
plane.SetOrigin([0.0, 0.0, 10.0])
plane.SetNormal([0.0, 0.0, 1.0])
pts = slicer.mrmlScene.AddNewNodeByClass('vtkMRMLMarkupsFiducialNode', 'MyPoints')
pts.AddControlPoint([5.0, 5.0, 25.0])
print('CREATED', plane.GetName(), pts.GetName())
```

```python
# script 2
import numpy as np
plane = slicer.util.getNode('MyPlane')
point = np.array(slicer.util.getNode('MyPoints').GetNthControlPointPosition(0))
distance = abs(np.dot(point - np.array(plane.GetOrigin()), np.array(plane.GetNormal())))
with open(r'C:\data\out\distance.txt', 'w') as f:
    f.write(str(distance))
print('DONE distance mm', distance)
```

Write the number the user asked for to their file with `open(path, 'w')` as in the first script. When `DONE` is printed and the file is written, reply. Do not create a markup again after an error; get it with `slicer.util.getNode(name)`.

These do NOT exist: `curve.GetLength()`, `curve.GetArea()`, `pts.GetCentroid()`, `plane.GetDistanceToPoint`, `slicer.util.arrayFromMarkups`, `line.GetLength()`.
