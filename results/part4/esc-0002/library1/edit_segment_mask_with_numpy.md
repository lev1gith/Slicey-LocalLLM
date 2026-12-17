---
description: Use when a segment's voxel mask must be processed with numpy/scipy (grow or shrink by a margin in mm, keep the largest connected component, remove small islands, smooth), either in place or into a new segment
category: segment
sources: 13, 15, esc-0002
---
Read a segment's mask into `lm = slicer.vtkOrientedImageData()` (not `vtk.vtkOrientedImageData`). Use the static call `L.GetSegmentBinaryLabelmapRepresentation(segNode, segId, lm)`, where `L = slicer.vtkSlicerSegmentationsModuleLogic` without `()`. It takes three arguments and fills `lm`. It needs no volume. Take voxel spacing from `lm.GetSpacing()`. Avoid `slicer.util.arrayFromSegmentBinaryLabelmap` and `slicer.util.updateSegmentBinaryLabelmapFromArray` here: without a reference volume they fail with 'No reference volume is found'.

Split the work into two scripts. The first loads the file once with `slicer.util.loadSegmentation(path)`, names the node and prints the segment names. The second (below) gets the node with `getNode`, edits the mask, writes it back and reads it again. The second script is safe to rerun. Never rerun the loader, or you get duplicate nodes.

- **Grow or shrink by a margin in mm:** don't build structuring elements by hand. Use the Euclidean distance transform with `sp = lm.GetSpacing()[::-1]`. Shrink: `ndimage.distance_transform_edt(np.pad(mask, 1), sampling=sp)[1:-1, 1:-1, 1:-1] > r`. Grow: `ndimage.distance_transform_edt(~mask, sampling=sp) <= r`.
- **Largest connected component:** label the mask with `ndimage.label` and keep the label with the most voxels.
- **Smoothing:** blur the mask as float with `ndimage.gaussian_filter` and keep values `>= 0.5`. A size in mm is the standard deviation; divide it by the spacing in (z, y, x) order.
- **Keeping the original segment:** write into a new segment from `s.AddEmptySegment('', newName, color)` and call `s.SeparateSegmentLabelmap(newId)` before writing. Otherwise both segments may share one layer, and the write changes the original too. Building the output with `out.DeepCopy(lm)` keeps the original grid geometry.

Always reshape scalars with `.reshape(lm.GetDimensions()[::-1])`. These do NOT exist: `vtk.vtkOrientedImageData`, `segNode.GetReferenceVolumeNode()`, `displayNode.GetSpacing()`, `slicer.util.getSegmentBinaryLabelmapRepresentation`, `segment.GetData()`, `vtk.vtkConnectedComponentsSegmentation`.

```python
import vtk, numpy as np
from vtk.util import numpy_support as ns
from scipy import ndimage
L = slicer.vtkSlicerSegmentationsModuleLogic
seg = slicer.util.getNode('MySegmentation')
s = seg.GetSegmentation()
sid = s.GetSegmentIdBySegmentName('MySegment')
def read(segId):
    lm = slicer.vtkOrientedImageData()
    L.GetSegmentBinaryLabelmapRepresentation(seg, segId, lm)
    return lm, ns.vtk_to_numpy(lm.GetPointData().GetScalars()).reshape(lm.GetDimensions()[::-1]) > 0
lm, mask = read(sid)
sp = lm.GetSpacing()[::-1]
r = 3.0
result = ndimage.distance_transform_edt(np.pad(mask, 1), sampling=sp)[1:-1, 1:-1, 1:-1] > r
# grow: result = ndimage.distance_transform_edt(~mask, sampling=sp) <= r
# largest component: lab, n = ndimage.label(mask); result = lab == (np.argmax(np.bincount(lab.ravel())[1:]) + 1)
out = slicer.vtkOrientedImageData()
out.DeepCopy(lm)
out.GetPointData().SetScalars(ns.numpy_to_vtk(result.astype(np.uint8).ravel(), deep=True, array_type=vtk.VTK_UNSIGNED_CHAR))
old = s.GetSegmentIdBySegmentName('MyNewSegment')
if old:
    s.RemoveSegment(old)
target = s.AddEmptySegment('', 'MyNewSegment', [0.0, 0.5, 1.0])   # or target = sid to edit in place
s.SeparateSegmentLabelmap(target)
L.SetBinaryLabelmapToSegment(out, seg, target, L.MODE_REPLACE)
_, back = read(target)
_, orig = read(sid)
print(int(mask.sum()), int(orig.sum()), int(result.sum()), int(back.sum()), [s.GetNthSegment(i).GetName() for i in range(s.GetNumberOfSegments())])
```

Before replying, look only at the printed read-back line. The written segment's count must equal `result.sum()`. If the original was meant to stay unchanged, its read-back count must equal the first number. The segment names must be the ones the user asked for, with no duplicates.
