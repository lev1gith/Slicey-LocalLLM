---
description: Use when the user has landmarks (a point list loaded from a file) and wants the distances between all pairs of landmarks (every pair once) in a table node with the columns From, To and Distance, which landmark is closest (nearest) to a position with its label and distance written to a file, or an ROI markup that is the bounding box (smallest axis-aligned box) containing all the landmarks
category: measure
sources: 373, 374, 375
---
Use these two scripts as they are; change only the path, the names and the three switches (`table_name`, `position`, `roi_name`).

```python
# script 1: only load
pts = slicer.util.loadMarkups(r'C:\data\points.mrk.json')     # the path is the only argument
pts.SetName('MyPoints')
print('LOADED', pts.GetName(), [pts.GetNthControlPointLabel(i) for i in range(pts.GetNumberOfControlPoints())])
```

```python
# script 2: send after the LOADED line
import vtk, numpy as np
pts = slicer.util.getNode('MyPoints')
count = pts.GetNumberOfControlPoints()
labels = [pts.GetNthControlPointLabel(i) for i in range(count)]
P = np.array([pts.GetNthControlPointPosition(i) for i in range(count)])      # positions, RAS

table_name = None                # 'MyTable': table node with one row for every pair of landmarks
columns = ('From', 'To', 'Distance')
if table_name:
    pairs = [(i, j) for i in range(count) for j in range(i + 1, count)]      # each pair once
    tbl = slicer.mrmlScene.GetFirstNodeByName(table_name) or slicer.mrmlScene.AddNewNodeByClass('vtkMRMLTableNode', table_name)
    tbl.RemoveAllColumns()
    from_col = vtk.vtkStringArray()
    from_col.SetName(columns[0])
    to_col = vtk.vtkStringArray()
    to_col.SetName(columns[1])
    distance_col = vtk.vtkDoubleArray()
    distance_col.SetName(columns[2])
    for i, j in pairs:
        from_col.InsertNextValue(labels[i])
        to_col.InsertNextValue(labels[j])
        distance_col.InsertNextValue(float(np.linalg.norm(P[i] - P[j])))
    tbl.AddColumn(from_col)
    tbl.AddColumn(to_col)
    tbl.AddColumn(distance_col)
    print('TABLE', tbl.GetName(), tbl.GetNumberOfRows(), 'rows')

position = None                  # [12.0, 4.0, 6.0]: find the landmark closest to this RAS position and write its label and distance
if position:
    d = np.linalg.norm(P - np.array(position), axis=1)
    nearest = int(d.argmin())                                    # d.argmax() for the farthest
    with open(r'C:\data\out\result.txt', 'w') as f:
        f.write(labels[nearest] + ' ' + str(float(d[nearest])))
    print('NEAREST', labels[nearest], float(d[nearest]), 'mm')

roi_name = None                  # 'MyROI': ROI markup that is the smallest axis-aligned box containing all the landmarks
if roi_name:
    roi = slicer.mrmlScene.GetFirstNodeByName(roi_name) or slicer.mrmlScene.AddNewNodeByClass('vtkMRMLMarkupsROINode', roi_name)
    roi.SetCenter(((P.min(axis=0) + P.max(axis=0)) / 2.0).tolist())
    roi.SetSize((P.max(axis=0) - P.min(axis=0)).tolist())
    print('ROI', roi.GetName(), 'center', roi.GetCenter(), 'size', roi.GetSize())
print('DONE', count, 'landmarks', labels)
```

When `DONE` is printed the task is finished: reply with the printed result and do not run it again.

Notes: `ExportControlPointsToTable` makes a table of coordinates (label, r, a, s), not of distances; do not use it here. These do NOT exist: `tbl.AddColumn(name)` with a text, `tbl.AddRow`, `pts.GetControlPointLabels()`, `roi.SetBounds`, `slicer.util.arrayFromMarkups`. `pandas` is not installed.
