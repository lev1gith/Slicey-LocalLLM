---
description: Use when the user wants to know where a transform moves (sends, maps) a given point, which point is moved onto a given position such as the origin, a point list with a control point at the transformed position, or the world (RAS) coordinates of the points of a point list that is under a transform (not hardened) written to a file (csv with label, R, A, S)
category: transform
sources: 274, 277, 278
---
Script 1 only loads: the transform file with `t = slicer.util.loadTransform(path)`, a point list with `slicer.util.loadMarkups(path)` and `SetName`; it prints `LOADED`. Then send ONE of these scripts once.

**Where a transform moves one point, or which point it moves onto a position:**

```python
# script 2: send after the LOADED line
import numpy as np
point = (10.0, 0.0, 0.0)          # R, A, S
find = 'moved'                    # 'moved' = where the transform moves this point; 'source' = which point the transform moves onto this point (for example onto the origin (0, 0, 0))
new_list_name = None              # 'MyPointList' = create a point list with one control point at the result
output_path = None                # r'C:\data\out\point.txt' = write the R, A, S of the result to this file
M = slicer.util.arrayFromTransformMatrix(t)          # 4x4 matrix of the linear transform
if find == 'source':
    M = np.linalg.inv(M)
result = M @ np.array([point[0], point[1], point[2], 1.0])
if new_list_name:
    new_list = slicer.mrmlScene.AddNewNodeByClass('vtkMRMLMarkupsFiducialNode', new_list_name)
    new_list.AddControlPoint(float(result[0]), float(result[1]), float(result[2]))
if output_path:
    with open(output_path, 'w') as f:
        f.write(str(round(float(result[0]), 4)) + ', ' + str(round(float(result[1]), 4)) + ', ' + str(round(float(result[2]), 4)))
print('DONE', find, 'point of', point, 'is R A S', result[:3].round(4).tolist())
```

**World coordinates of a point list under a transform:**

```python
# script 2: send after the LOADED line
points = slicer.util.getNode('MyPoints')
output_path = r'C:\data\out\points_world.csv'
points.SetAndObserveTransformNodeID(t.GetID())       # under the transform; do not harden
lines = ['label,R,A,S']
for i in range(points.GetNumberOfControlPoints()):
    w = points.GetNthControlPointPositionWorld(i)    # position with the transform applied
    lines.append(points.GetNthControlPointLabel(i) + ',' + str(round(w[0], 4)) + ',' + str(round(w[1], 4)) + ',' + str(round(w[2], 4)))
with open(output_path, 'w') as f:
    f.write('\n'.join(lines) + '\n')
print('DONE', points.GetName(), 'under', points.GetParentTransformNode().GetName(), lines)
```

When `DONE` is printed the task is finished: reply with the printed coordinates; never run the script twice and never load the file again. `GetNthControlPointPosition(i)` is the position without the transform; `GetNthControlPointPositionWorld(i)` is the world position.

These do NOT exist: `t.TransformPoint`, `t.GetMatrix()`, `slicer.util.arrayFromTransform`, `points.GetControlPoints()`, `points.GetNthControlPointWorldPosition`, `slicer.util.transformPoint`.
