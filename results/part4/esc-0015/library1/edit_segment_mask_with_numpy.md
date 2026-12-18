---
description: Use when the user wants to change a segment's voxels with numpy/scipy, such as removing small islands, keeping only the largest connected component, or smoothing, either in place or into a new segment
category: segment
sources: 13, 15, esc-0015
---
Read the segment's mask into a numpy array, change the array, write it back, then read it again to confirm. This works even when the segmentation has no reference volume.

**Reading:** create `lm = slicer.vtkOrientedImageData()` and fill it with `L.GetSegmentBinaryLabelmapRepresentation(segNode, segId, lm)`, where `L = slicer.vtkSlicerSegmentationsModuleLogic` (no `()`). Always reshape the scalars with `.reshape(lm.GetDimensions()[::-1])`, because connected components are wrong on a flat array.

**If the segmentation is in a file:** load it once in its own script with `slicer.util.loadSegmentation(path)`, set the node name and print the segment names. Edit in a second script that finds the node with `slicer.util.getNode`. Running the loading script again adds a duplicate node.

**Choose the rule that fits the request:**
- **Remove small islands:** keep every component with `sizes >= minSize`, not just the largest. Use `>` if components exactly at the limit should go too.
- **Keep only the largest component:** use the `np.argmax` line, and only when the user asks for the largest one.
- **Smooth:** blur the mask as float and keep values `>= 0.5`. Convert a standard deviation in mm to voxels by dividing by the spacing in reversed (z, y, x) order.

To keep the original segment unchanged, write the result into a new segment made with `s.AddEmptySegment('', newName, color)`.

```python
import slicer, vtk, numpy as np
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
lab, n = ndimage.label(mask)
sizes = np.bincount(lab.ravel())[1:]   # sizes[c] belongs to label c + 1
minSize = 24   # replace with the user's limit, in voxels
result = np.isin(lab, np.nonzero(sizes >= minSize)[0] + 1)
# largest only: result = lab == (np.argmax(sizes) + 1)
# smoothing (replace 1.5 with the user's value in mm):
# result = ndimage.gaussian_filter(mask.astype(float), [1.5 / sp for sp in lm.GetSpacing()[::-1]]) >= 0.5
out = slicer.vtkOrientedImageData()
out.DeepCopy(lm)
out.GetPointData().SetScalars(ns.numpy_to_vtk(result.astype(np.uint8).ravel(), deep=True, array_type=vtk.VTK_UNSIGNED_CHAR))
target = sid   # or: target = s.AddEmptySegment('', 'MyNewSegment', [0.0, 0.5, 1.0])
L.SetBinaryLabelmapToSegment(out, seg, target, L.MODE_REPLACE)
_, back = read(target)
print('before', sizes.tolist(), int(mask.sum()))
print('after', np.bincount(ndimage.label(back)[0].ravel())[1:].tolist(), int(back.sum()), int(result.sum()))
print([s.GetNthSegment(i).GetName() for i in range(s.GetNumberOfSegments())])
```

**These do NOT exist:** `vtk.vtkOrientedImageData`, `segNode.GetReferenceVolumeNode()`, `displayNode.GetSpacing()`, `slicer.util.getSegmentBinaryLabelmapRepresentation`, `segment.GetData()`, `vtk.vtkConnectedComponentsSegmentation`.

**Avoid without a reference volume:** `slicer.util.arrayFromSegmentBinaryLabelmap` and `slicer.util.updateSegmentBinaryLabelmapFromArray` fail with 'No reference volume is found'.

**Before replying,** read the printed lines and report only what they show:
- The voxel count read back equals `result.sum()`.
- After removing small islands, the remaining sizes are exactly the earlier sizes that meet the limit. If one is missing, the wrong rule was used.
- After keeping the largest component, exactly one component remains.
- The segment names are the ones the user asked for.
