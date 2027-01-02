---
description: Use when the user wants an angle or a distance computed from two markups and written to a file: the angle in degrees between the directions of two lines, the angle between two planes, how far a point is from a line (distance from a point to a line), or the distance of a point from a plane
category: measure
sources: 183, 368, 369, 372
---
Script 1 creates the markups the user names; keep only the nodes that were asked for. Script 2 computes one `measure` and writes it.

```python
# script 1: create the markups
line_a = slicer.mrmlScene.AddNewNodeByClass('vtkMRMLMarkupsLineNode', 'MyLineA')
line_a.AddControlPoint([-15.0, 10.0, 30.0])     # the "from" point of the line, with its sign
line_a.AddControlPoint([45.0, 10.0, 30.0])      # the "to" point
line_b = slicer.mrmlScene.AddNewNodeByClass('vtkMRMLMarkupsLineNode', 'MyLineB')
line_b.AddControlPoint([5.0, 5.0, 0.0])
line_b.AddControlPoint([25.0, 25.0, 10.0])
plane_a = slicer.mrmlScene.AddNewNodeByClass('vtkMRMLMarkupsPlaneNode', 'MyPlaneA')
plane_a.SetOrigin([0.0, 0.0, 0.0])
plane_a.SetNormal([0.0, 0.0, 1.0])
plane_b = slicer.mrmlScene.AddNewNodeByClass('vtkMRMLMarkupsPlaneNode', 'MyPlaneB')
plane_b.SetOrigin([0.0, 0.0, 0.0])
plane_b.SetNormal([0.0, 1.0, 1.0])
pts = slicer.mrmlScene.AddNewNodeByClass('vtkMRMLMarkupsFiducialNode', 'MyPoints')
pts.AddControlPoint([5.0, 12.0, -9.0])
print('CREATED', [n.GetName() for n in slicer.util.getNodesByClass('vtkMRMLMarkupsNode')])
```

```python
# script 2: send after the CREATED line
import numpy as np

def points(name):                     # positions of the control points of a markup
    node = slicer.util.getNode(name)
    return [np.array(node.GetNthControlPointPosition(i)) for i in range(node.GetNumberOfControlPoints())]

measure = 'angle_lines'               # 'angle_lines', 'angle_planes', 'point_line_distance' or 'point_plane_distance'
if measure == 'angle_lines':
    u = points('MyLineA')[1] - points('MyLineA')[0]
    v = points('MyLineB')[1] - points('MyLineB')[0]
    result = np.degrees(np.arccos(np.dot(u, v) / (np.linalg.norm(u) * np.linalg.norm(v))))
if measure == 'angle_planes':
    u = np.array(slicer.util.getNode('MyPlaneA').GetNormal())
    v = np.array(slicer.util.getNode('MyPlaneB').GetNormal())
    result = np.degrees(np.arccos(abs(np.dot(u, v)) / (np.linalg.norm(u) * np.linalg.norm(v))))
if measure == 'point_line_distance':
    a, b = points('MyLineA')
    p = points('MyPoints')[0]
    result = np.linalg.norm(np.cross(p - a, b - a)) / np.linalg.norm(b - a)
if measure == 'point_plane_distance':
    plane = slicer.util.getNode('MyPlaneA')
    result = abs(np.dot(points('MyPoints')[0] - np.array(plane.GetOrigin()), np.array(plane.GetNormal())))
with open(r'C:\data\out\result.txt', 'w') as f:
    f.write(str(float(result)))
print('DONE', measure, float(result))
```

When `DONE` is printed the file is written: reply with the number and do not run it again. After an error in script 2 do not create the markups again; they are still in the scene.

These do NOT exist: `slicer.util.addLineMarkup`, `line.GetDirection()`, `line.GetAngle`, `plane.GetAngleTo`, `vtkMRMLMarkupsAngleNode.SetLines`, `line.SetPoint1`, `slicer.util.angleBetween`, `line.GetDistanceToPoint`.
