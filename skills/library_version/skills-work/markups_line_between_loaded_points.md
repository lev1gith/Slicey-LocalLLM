---
description: Use when the user wants a markups point list (fiducials) loaded from a file and the distance between two of its labeled control points measured, or a line markup created between them
category: measure
sources: 44
---
Use these two scripts as they are. Change only the paths and the names; keep every other line and add none. Send script 1, and when its `LOADED` line comes back send script 2 right away: no checking, listing or `dir()` calls in between.

```python
# script 1: only put the nodes in the scene (the file and the empty line)
pts = slicer.util.loadMarkups(r'C:\data\points.mrk.json')   # the path is the only argument
pts.SetName("MyPoints")
line = slicer.mrmlScene.AddNewNodeByClass("vtkMRMLMarkupsLineNode", "MyLine")
print('LOADED', pts.GetName(), 'CREATED', line.GetName(), 'labels', [pts.GetNthControlPointLabel(i) for i in range(pts.GetNumberOfControlPoints())])
```

```python
# script 2: send after the LOADED line; after an error fix and resend only this script
pts = slicer.util.getNode("MyPoints")
line = slicer.util.getNode("MyLine")
pos = {}
for i in range(pts.GetNumberOfControlPoints()):
    p = [0.0, 0.0, 0.0]
    pts.GetNthControlPointPositionWorld(i, p)
    pos[pts.GetNthControlPointLabel(i)] = p
line.RemoveAllControlPoints()
line.AddControlPoint(pos["LabelA"])
line.AddControlPoint(pos["LabelB"])
print('DONE', line.GetName(), line.GetNumberOfControlPoints(), 'points, length', line.GetLineLengthWorld(), 'mm')
```

When the result shows the `DONE` line, the task is finished: reply with the printed length.

Notes: the line node is created in script 1 only, never in script 2. A control point's name is its label, `GetNthControlPointLabel(i)`. These do NOT exist: `GetNthControlPointTitle`, `GetNthControlPointIndex`, `GetControlPointLabels()`, `slicer.util.loadMarkups(path, properties)`.
