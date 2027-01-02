---
description: Use when the user wants a markups point list (fiducials) loaded from a file and the distance between two of its labeled control points measured, or a line markup created between them (from one named landmark to another), with the length of the line in mm written to a file, rounded to a number of decimals
category: measure
sources: 44, 367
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
length = line.GetLineLengthWorld()
decimals = 'CHOOSE'              # replace CHOOSE: 1 when the user says rounded to one decimal, 2 for two decimals; None (no quotes) when no rounding is asked
if decimals is not None:
    length = round(length, decimals)
length_file = None               # r'C:\data\out\length.txt' when the length must be written to a file
if length_file:
    with open(length_file, 'w') as f:
        f.write(str(length))
print('DONE', line.GetName(), line.GetNumberOfControlPoints(), 'points, length', length, 'mm')
```

When the result shows the `DONE` line, the task is finished: reply with the printed length.

Notes: the line node is created in script 1 only, never in script 2. A control point's name is its label, `GetNthControlPointLabel(i)`. These do NOT exist: `GetNthControlPointTitle`, `GetNthControlPointIndex`, `GetControlPointLabels()`, `slicer.util.loadMarkups(path, properties)`.
