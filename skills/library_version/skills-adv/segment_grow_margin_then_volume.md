---
description: Use when the user wants a segment itself grown (or shrunk) by a margin in mm and then its new volume in mm3 (the volume after growing) written to a file
category: measure
sources: 355
---
Use these two scripts as they are; change only the path, the names, the margin and the file path.

```python
# script 1: only load
seg = slicer.util.loadSegmentation(r'C:\data\my.seg.nrrd')
seg.SetName('MySegmentation')
print('LOADED', seg.GetName(), [seg.GetSegmentation().GetSegment(i).GetName() for i in seg.GetSegmentation().GetSegmentIDs()])
```

```python
# script 2: send after the LOADED line
import numpy as np
from scipy import ndimage
seg = slicer.util.getNode('MySegmentation')
sid = seg.GetSegmentation().GetSegmentIdBySegmentName('MySegment')
margin_mm = 2.0                  # positive grows the segment, negative shrinks it
grid = slicer.mrmlScene.AddNewNodeByClass('vtkMRMLLabelMapVolumeNode', 'TempGrid')
slicer.modules.segmentations.logic().ExportAllSegmentsToLabelmapNode(seg, grid, slicer.vtkSegmentation.EXTENT_REFERENCE_GEOMETRY)
mask = slicer.util.arrayFromSegmentBinaryLabelmap(seg, sid, grid) > 0
mm = grid.GetSpacing()[::-1]
if margin_mm >= 0:
    result = ndimage.distance_transform_edt(~mask, sampling=mm) <= margin_mm
else:
    result = ndimage.distance_transform_edt(mask, sampling=mm) > -margin_mm
slicer.util.updateSegmentBinaryLabelmapFromArray(result.astype(np.uint8), seg, sid, grid)     # the segment itself is changed
volume_mm3 = float(result.sum() * np.prod(grid.GetSpacing()))
slicer.mrmlScene.RemoveNode(grid)
with open(r'C:\data\out\result.txt', 'w') as f:
    f.write(str(volume_mm3))
print('DONE', int(mask.sum()), '->', int(result.sum()), 'voxels, new volume mm3', volume_mm3)
```

When `DONE` is printed the segment is grown and the file is written: reply with the volume. Do not run script 2 again: it would grow the segment a second time.

These do NOT exist: `segment.GetVolume()`, `seg.GrowSegment`, `slicer.util.arrayFromSegment`, `s.GetSegmentStatistics`.
