---
description: Use when the user wants a segment inverted or a new segment with every voxel that is NOT in a segment (the complement, everything outside segment A, "Not A") on the grid of the segmentation
category: segment
sources: 169
---
Send these two scripts exactly; change only the path, the names `MySegmentation`, `A` and `Not A`.

```python
# script 1: only load
seg = slicer.util.loadSegmentation(r'C:\data\my.seg.nrrd')
seg.SetName('MySegmentation')
print('LOADED', seg.GetName())
```

```python
# script 2: send after the LOADED line, once
import numpy as np
seg = slicer.util.getNode('MySegmentation')
s = seg.GetSegmentation()
grid = slicer.mrmlScene.AddNewNodeByClass('vtkMRMLLabelMapVolumeNode', 'TempGrid')
slicer.modules.segmentations.logic().ExportAllSegmentsToLabelmapNode(seg, grid, slicer.vtkSegmentation.EXTENT_REFERENCE_GEOMETRY)
a = slicer.util.arrayFromSegmentBinaryLabelmap(seg, s.GetSegmentIdBySegmentName('A'), grid) > 0
sid = s.AddEmptySegment('', 'Not A')
slicer.util.updateSegmentBinaryLabelmapFromArray((~a).astype(np.uint8), seg, sid, grid)
slicer.mrmlScene.RemoveNode(grid)
print('DONE', [s.GetSegment(i).GetName() for i in s.GetSegmentIDs()], 'A', int(a.sum()), 'Not A', int((~a).sum()), 'grid', a.shape)
```

When `DONE` is printed the new segment exists and A is unchanged: reply. Running script 2 again would add a second `Not A`.
