---
description: Use when the user wants the size or extent of the axis-aligned bounding box of a segment (its width, depth and height along R, A and S in mm)
category: measure
sources: 192
---
Use these two scripts as they are; change only the path, the names and the file path.

```python
# script 1: only load
seg = slicer.util.loadSegmentation(r'C:\data\my.seg.nrrd')
seg.SetName('MySegmentation')
print('LOADED', seg.GetName())
```

```python
# script 2: send after the LOADED line
import numpy as np
seg = slicer.util.getNode('MySegmentation')
sid = seg.GetSegmentation().GetSegmentIdBySegmentName('MySegment')
grid = slicer.mrmlScene.AddNewNodeByClass('vtkMRMLLabelMapVolumeNode', 'TempGrid')
slicer.modules.segmentations.logic().ExportAllSegmentsToLabelmapNode(seg, grid, slicer.vtkSegmentation.EXTENT_REFERENCE_GEOMETRY)
kji = np.argwhere(slicer.util.arrayFromSegmentBinaryLabelmap(seg, sid, grid) > 0)
count = kji.max(axis=0) - kji.min(axis=0) + 1        # number of voxels along k, j, i
sp = grid.GetSpacing()
size_r = float(count[2] * sp[0])
size_a = float(count[1] * sp[1])
size_s = float(count[0] * sp[2])
slicer.mrmlScene.RemoveNode(grid)
with open(r'C:\data\out\bbox.txt', 'w') as f:
    f.write(str(size_r) + ' ' + str(size_a) + ' ' + str(size_s))
print('DONE bounding box size mm along R, A, S:', size_r, size_a, size_s)
```

When `DONE` is printed the file is written: reply with the three numbers and do not run it again. Keep the `count` and `size` lines exactly as they are.

These do NOT exist: `seg.GetSegmentBounds`, `segment.GetBounds` as a tight box, `slicer.util.segmentBoundingBox`.
