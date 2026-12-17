---
description: Use when a segment's voxel mask must be changed with numpy/scipy (grow or shrink by a margin in mm, keep the largest connected component, remove small islands, smooth), either in place or saved as a new segment
category: segment
sources: 13, 15, esc-0002
---
Use **one script that is safe to run again**. It finds the segmentation node by name and loads the file only if the node is missing. Then it sets the name, edits the mask, writes the result and reads it back. Copy the example as it is, including the imports (`np` is needed). Change only the path, the names, the radius and the `result =` line.

Read a mask with the static call `L.GetSegmentBinaryLabelmapRepresentation(seg, segId, lm)`. Here `L = slicer.vtkSlicerSegmentationsModuleLogic` (no `()`) and `lm = slicer.vtkOrientedImageData()`. This works without a reference volume. Do not use `slicer.util.arrayFromSegmentBinaryLabelmap` or `updateSegmentBinaryLabelmapFromArray` here, because they fail with 'No reference volume is found'. `out.DeepCopy(lm)` keeps the segment's grid geometry.

- **Shrink by r mm:** `ndimage.distance_transform_edt(np.pad(mask, 1), sampling=sp)[1:-1, 1:-1, 1:-1] > r`
- **Grow by r mm:** `ndimage.distance_transform_edt(~mask, sampling=sp) <= r`
- **Keep the largest component:** `lab, n = ndimage.label(mask)`, then `result = lab == (np.argmax(np.bincount(lab.ravel())[1:]) + 1)`
- **Smooth:** `ndimage.gaussian_filter(mask.astype(float), [mm / x for x in sp]) >= 0.5`

Do not build structuring elements by hand.

When the user wants the result as a separate or new segment, add a new segment to the same node; do not write a file. If the original must stay as it is, **never** pass the original `sid` to `SetBinaryLabelmapToSegment`. Only edit in place (`target = sid`) when the user asks for that. Do not create closed surfaces, export STL or call `saveNode` unless the user wants a file. No second script is needed: the prints at the end show the result.

```python
import vtk, numpy as np
from vtk.util import numpy_support as ns
from scipy import ndimage
L = slicer.vtkSlicerSegmentationsModuleLogic
found = [n for n in slicer.util.getNodesByClass('vtkMRMLSegmentationNode') if n.GetName() == 'MySegmentation']
seg = found[0] if found else slicer.util.loadSegmentation(path)
seg.SetName('MySegmentation')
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
out = slicer.vtkOrientedImageData()
out.DeepCopy(lm)
out.GetPointData().SetScalars(ns.numpy_to_vtk(result.astype(np.uint8).ravel(), deep=True, array_type=vtk.VTK_UNSIGNED_CHAR))
old = s.GetSegmentIdBySegmentName('MyNewSegment')
if old:
    s.RemoveSegment(old)
target = s.AddEmptySegment('', 'MyNewSegment', [0.0, 0.5, 1.0])
s.SeparateSegmentLabelmap(target)
L.SetBinaryLabelmapToSegment(out, seg, target, L.MODE_REPLACE)
_, back = read(target)
_, orig = read(sid)
print(int(mask.sum()), int(orig.sum()), int(result.sum()), int(back.sum()))
print([s.GetNthSegment(i).GetName() for i in range(s.GetNumberOfSegments())])
print([n.GetName() for n in slicer.util.getNodesByClass('vtkMRMLSegmentationNode')])
```

Before replying, read the output:

- The 3rd and 4th numbers must match.
- If the original must stay as it is, the 1st and 2nd numbers must match.
- The segment names must be the ones the user wants.
- Only one node should have the requested name.

If an earlier run changed the original segment by mistake, call `slicer.mrmlScene.RemoveNode(seg)` and run the script again. It will reload the file. Then reply.

These do NOT exist: `vtk.vtkOrientedImageData`, `segNode.GetReferenceVolumeNode()`, `segment.GetData()`, `slicer.util.getSegmentBinaryLabelmapRepresentation`.
