---
description: Use when the user wants the content of an existing segment replaced with the Logical operators Copy, Clear or Fill: overwrite segment B with a copy of segment A so the two cover the same voxels, clear a segment (it remains in the list under its name without any voxels, empty it), or fill a segment completely so that it covers every voxel of the segmentation's grid
category: segment
sources: 312, 314, 315
---
These operations change a segment that already exists. No segment is added: the segmentation keeps the segments it has. Use these two scripts as they are; change only the path, the names and `operation`.

```python
# script 1: only put the nodes in the scene
seg = slicer.util.loadSegmentation(r'C:\data\my.seg.nrrd')
seg.SetName('MySegmentation')
print('LOADED', seg.GetName(), seg.GetID(), [seg.GetSegmentation().GetSegment(i).GetName() for i in seg.GetSegmentation().GetSegmentIDs()])
```

```python
# script 2: send after the LOADED line; after an error fix and resend only this script
import numpy as np
operation = 'copy'          # 'copy': the target gets exactly the voxels of the source. 'clear': the target loses all voxels. 'fill': the target covers the whole grid
target_name = 'B'           # the existing segment that is changed
source_name = 'A'           # used only by 'copy'; this segment is left unchanged
seg = slicer.util.getNode('MySegmentation')
s = seg.GetSegmentation()
target = s.GetSegmentIdBySegmentName(target_name)
grid = slicer.mrmlScene.AddNewNodeByClass('vtkMRMLLabelMapVolumeNode', 'TempGrid')
slicer.modules.segmentations.logic().ExportAllSegmentsToLabelmapNode(seg, grid, slicer.vtkSegmentation.EXTENT_REFERENCE_GEOMETRY)
shape = slicer.util.arrayFromVolume(grid).shape
if operation == 'copy':
    mask = slicer.util.arrayFromSegmentBinaryLabelmap(seg, s.GetSegmentIdBySegmentName(source_name), grid) > 0
elif operation == 'fill':
    mask = np.ones(shape, bool)
else:
    mask = np.zeros(shape, bool)
slicer.util.updateSegmentBinaryLabelmapFromArray(mask.astype(np.uint8), seg, target, grid)
counts = {s.GetSegment(i).GetName(): int(slicer.util.arrayFromSegmentBinaryLabelmap(seg, i, grid).sum()) for i in s.GetSegmentIDs()}
slicer.mrmlScene.RemoveNode(grid)
print('DONE', operation, target_name, 'grid', shape[::-1], 'voxels per segment:', counts)
```

When the `DONE` line is printed the task is finished: reply with the printed voxel counts and do not run another script. The other segments keep their voxels; overlap between segments is allowed.

`target` must be an existing segment, found with `GetSegmentIdBySegmentName`. Never call `AddEmptySegment` here: it would make a second segment with the same name.
