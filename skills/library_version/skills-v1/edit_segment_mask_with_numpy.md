---
description: Use when the user wants a segment's mask processed voxel by voxel, such as keeping the largest connected component, removing small islands or smoothing, either in place or into a new segment
category: segment
sources: 13, 15
---
Read the segment as a `slicer.vtkOrientedImageData`, process it with numpy and `scipy.ndimage` (both installed), and write it back with `slicer.vtkSlicerSegmentationsModuleLogic`. This works even without a reference volume, where `slicer.util.arrayFromSegmentBinaryLabelmap(seg, segId)` fails with a 'No reference volume is found' error.

- Largest component: label with `ndimage.label(mask)` and keep the label with the largest count.
- Gaussian smoothing: blur the mask as float with `ndimage.gaussian_filter` and keep values `>= 0.5`. Treat a size given in mm as the standard deviation and divide it by the voxel spacing. The array is in (k, j, i) order, so reverse the spacing.
- To keep the original, write the result into a new segment from `s.AddEmptySegment('', newName, color)`.

These do NOT exist: `vtk.vtkConnectedComponentsSegmentation`, `segment.GetData()`, `segment.SetData()`, `vtkImageGaussianSmooth` from `vtkCommonDataModel`, `pynrrd`. Don't parse segmentation files by hand. Do everything in one script, because variables are lost between calls.

```python
import vtk, numpy as np
from vtk.util import numpy_support as ns
from scipy import ndimage
L = slicer.vtkSlicerSegmentationsModuleLogic
seg = slicer.util.getNode('MySegmentation')
s = seg.GetSegmentation()
sid = s.GetSegmentIdBySegmentName('MySegment')
lm = slicer.vtkOrientedImageData()
L.GetSegmentBinaryLabelmapRepresentation(seg, sid, lm)
d = lm.GetDimensions()
mask = ns.vtk_to_numpy(lm.GetPointData().GetScalars()).reshape(d[::-1]) > 0
# largest component:
lab, n = ndimage.label(mask)
sizes = np.bincount(lab.ravel())[1:]
result = lab == (np.argmax(sizes) + 1)
# or smoothing: sd = 1.5  # mm
# result = ndimage.gaussian_filter(mask.astype(float), [sd / sp for sp in lm.GetSpacing()[::-1]]) >= 0.5
out = slicer.vtkOrientedImageData(); out.DeepCopy(lm)
out.GetPointData().SetScalars(ns.numpy_to_vtk(result.astype(np.uint8).ravel(), deep=True, array_type=vtk.VTK_UNSIGNED_CHAR))
target = sid   # or: target = s.AddEmptySegment('', 'MyNewSegment', [0.0, 0.5, 1.0])
L.SetBinaryLabelmapToSegment(out, seg, target, L.MODE_REPLACE)
print(n, sorted(sizes.tolist(), reverse=True)[:5], int(mask.sum()), '->', int(result.sum()))
print([s.GetNthSegment(i).GetName() for i in range(s.GetNumberOfSegments())])
```

Before replying, read the target segment back with `GetSegmentBinaryLabelmapRepresentation` and confirm its voxel count. After keeping the largest component, run `ndimage.label` again and confirm it finds exactly one. Also check the segment list has the names the user expects.
