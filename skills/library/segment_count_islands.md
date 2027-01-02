---
description: Use when the user wants to know how many separate islands (connected components, pieces) a segment consists of, or the size (number of voxels) of each island, also as a table node with one row per island, biggest island first
category: measure
sources: 168, 365
---
Load the segmentation in a first script of its own, then send this script once:

```python
# script 2: send after the LOADED line
import numpy as np
from scipy import ndimage
seg = slicer.util.getNode('MySegmentation')
s = seg.GetSegmentation()
sid = s.GetSegmentIdBySegmentName('MySegment')
grid = slicer.mrmlScene.AddNewNodeByClass('vtkMRMLLabelMapVolumeNode', 'TempGrid')
slicer.modules.segmentations.logic().ExportAllSegmentsToLabelmapNode(seg, grid, slicer.vtkSegmentation.EXTENT_REFERENCE_GEOMETRY)
mask = slicer.util.arrayFromSegmentBinaryLabelmap(seg, sid, grid) > 0
slicer.mrmlScene.RemoveNode(grid)
labels, count = ndimage.label(mask)
sizes = sorted(np.bincount(labels.ravel())[1:].tolist(), reverse=True)
count_file = r'C:\data\out\island_count.txt'      # None when the user wants no file
if count_file:
    with open(count_file, 'w') as f:
        f.write(str(count))
table_name = None                                   # 'MyTable': put the island sizes, biggest first, into this table node
column_name = 'Voxels'
if table_name:
    import vtk
    tbl = slicer.mrmlScene.GetFirstNodeByName(table_name) or slicer.mrmlScene.AddNewNodeByClass('vtkMRMLTableNode', table_name)
    tbl.RemoveAllColumns()
    col = vtk.vtkDoubleArray()
    col.SetName(column_name)
    for size in sizes:
        col.InsertNextValue(size)
    tbl.AddColumn(col)
print('DONE', s.GetSegment(sid).GetName(), 'islands', count, 'sizes in voxels', sizes)
```

When `DONE` is printed, the task is finished: reply with the number of islands and their sizes. The segment itself is not changed, and the table is filled by this script only (one column, one row per island).
