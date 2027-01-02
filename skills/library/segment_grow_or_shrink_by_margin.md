---
description: Use when the user wants a segment grown (dilated, expanded) or shrunk (eroded) by a margin in mm, with the result saved as a separate segment named by the user, preserving the segmentation geometry
category: segment
sources: 16
---
Use these two scripts as they are. Change only the path, the names and the number; keep every other line. Send script 1, and when its `LOADED` line comes back send script 2 right away: no checking, listing or `dir()` calls in between.

```python
# script 1: only put the nodes in the scene
seg = slicer.util.loadSegmentation(r'C:\data\my.seg.nrrd')
seg.SetName('MySegmentation')
print('LOADED', seg.GetName(), seg.GetID(), [seg.GetSegmentation().GetSegment(i).GetName() for i in seg.GetSegmentation().GetSegmentIDs()])
```

```python
# script 2: send after the LOADED line; after an error fix and resend only this script
import vtk, numpy as np
from vtk.util import numpy_support as ns
from scipy import ndimage
L = slicer.vtkSlicerSegmentationsModuleLogic
seg = slicer.util.getNode('MySegmentation')
s = seg.GetSegmentation()
sid = s.GetSegmentIdBySegmentName('MySegment')
lm = slicer.vtkOrientedImageData()
seg.GetBinaryLabelmapRepresentation(sid, lm)
mask = ns.vtk_to_numpy(lm.GetPointData().GetScalars()).reshape(lm.GetDimensions()[::-1]) > 0
mm = lm.GetSpacing()[::-1]
result = ndimage.distance_transform_edt(~mask, sampling=mm) <= 3.0   # grow by 3 mm
# to shrink by 3 mm instead: result = ndimage.distance_transform_edt(mask, sampling=mm) > 3.0
out = slicer.vtkOrientedImageData()
out.DeepCopy(lm)
out.GetPointData().SetScalars(ns.numpy_to_vtk(result.astype(np.uint8).ravel(), deep=True, array_type=vtk.VTK_UNSIGNED_CHAR))
target = s.AddEmptySegment('', 'MyNewSegment', [0.0, 0.5, 1.0])
L.SetBinaryLabelmapToSegment(out, seg, target, L.MODE_REPLACE)
print('DONE: result is saved in the scene as segment', s.GetSegment(target).GetName(), '- no file to write.', int(mask.sum()), '->', int(result.sum()), 'voxels', [s.GetSegment(i).GetName() for i in s.GetSegmentIDs()])
```

This writes the result into a new segment and keeps the original. To change the original segment itself, replace the `target` line with `target = sid`. When the result shows the `DONE` line, the task is finished: reply with the printed numbers and do not run the script again.

`result` must stay a separate line. `L` is a class, used without `()`. These do NOT exist: `vtk.vtkOrientedImageData`, `slicer.util.arrayFromSegment`, `segment.GetData()`.
