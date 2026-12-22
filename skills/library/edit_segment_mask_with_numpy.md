---
description: Use when the user wants a segment's voxel mask processed with numpy/scipy, for example keeping the largest connected component, removing small islands or smoothing, either in place or into a new segment
category: segment
sources: 13, 15
---
Read a segment's mask into `lm = slicer.vtkOrientedImageData()` (not `vtk.vtkOrientedImageData`) with the static call `L.GetSegmentBinaryLabelmapRepresentation(segNode, segId, lm)`, where `L = slicer.vtkSlicerSegmentationsModuleLogic` without `()`. It takes three arguments and fills `lm`. This works without any volume; get voxel spacing from `lm.GetSpacing()`. Without a reference volume, `slicer.util.arrayFromSegmentBinaryLabelmap` and `slicer.util.updateSegmentBinaryLabelmapFromArray` fail with 'No reference volume is found', so avoid them here.

Use two scripts. The first loads the file once with `slicer.util.loadSegmentation(path)`, sets the name and prints the segment names. The second (below) fetches the node with `getNode`, edits the mask, writes it back and reads it again. The second script can be rerun safely; never rerun the loader.

- Largest connected component: label the mask with `ndimage.label` and keep the label with the most voxels.
- Smoothing: blur the mask as float with `ndimage.gaussian_filter` and keep values `>= 0.5`. A size given in mm is the standard deviation; divide it by the spacing in reversed (z, y, x) order.
- To keep the original segment, write the result into a new one from `s.AddEmptySegment('', newName, color)`.

Always reshape the scalars with `.reshape(lm.GetDimensions()[::-1])`; a flat array gives wrong components. The labelmap may be shared with other segments, so select this segment's voxels with `== s.GetSegment(segId).GetLabelValue()`, not `> 0`. These do NOT exist: `vtk.vtkOrientedImageData`, `segNode.GetReferenceVolumeNode()`, `displayNode.GetSpacing()`, `slicer.util.getSegmentBinaryLabelmapRepresentation`, `segment.GetData()`, `vtk.vtkConnectedComponentsSegmentation`.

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
    return lm, ns.vtk_to_numpy(lm.GetPointData().GetScalars()).reshape(lm.GetDimensions()[::-1]) == s.GetSegment(segId).GetLabelValue()
lm, mask = read(sid)
lab, n = ndimage.label(mask)
sizes = np.bincount(lab.ravel())[1:]
result = lab == (np.argmax(sizes) + 1)
# smoothing: result = ndimage.gaussian_filter(mask.astype(float), [1.5 / sp for sp in lm.GetSpacing()[::-1]]) >= 0.5
out = slicer.vtkOrientedImageData()
out.DeepCopy(lm)
out.GetPointData().SetScalars(ns.numpy_to_vtk(result.astype(np.uint8).ravel(), deep=True, array_type=vtk.VTK_UNSIGNED_CHAR))
target = sid   # or: target = s.AddEmptySegment('', 'MyNewSegment', [0.0, 0.5, 1.0])
L.SetBinaryLabelmapToSegment(out, seg, target, L.MODE_REPLACE)
_, back = read(target)
print(n, int(mask.sum()), '->', int(back.sum()), ndimage.label(back)[1], [s.GetNthSegment(i).GetName() for i in range(s.GetNumberOfSegments())])
```

Base the reply on the read-back line only. The voxel count must equal `result.sum()`. After keeping the largest component there must be exactly one component. The segment names must match what the user expects.
