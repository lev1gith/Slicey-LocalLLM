---
description: Use when the user wants to clean up or change a segment's voxels: remove small islands (connected components), keep only the largest one, split islands into segments, or smooth the mask, in place or into a new segment
category: segment
sources: 13, 15, esc-0015
---
To edit connected components in place, use the Segment Editor `Islands` effect. Use numpy for smoothing or for writing the result into a new segment. Neither way needs a reference volume.

Copy the whole script, replace the names, `path` and edit settings with the user's, and run it once. It loads the file only if the segmentation is not in the scene yet.

```python
import numpy as np
from scipy import ndimage
from vtk.util import numpy_support as ns
found = [n for n in slicer.util.getNodesByClass('vtkMRMLSegmentationNode') if n.GetName() == 'MySegmentation']
seg = found[0] if found else slicer.util.loadSegmentation(path)
seg.SetName('MySegmentation')
s = seg.GetSegmentation()
sid = s.GetSegmentIdBySegmentName('MySegment')

def read(segId):
    g = s.GetSegment(segId)
    lm = g.GetRepresentation('Binary labelmap')
    a = ns.vtk_to_numpy(lm.GetPointData().GetScalars()).reshape(lm.GetDimensions()[::-1])
    return lm, a == g.GetLabelValue()

def sizes(mask):
    return np.bincount(ndimage.label(mask)[0].ravel())[1:].tolist()

print('before', sizes(read(sid)[1]))
# --- edit part ---
w = slicer.qMRMLSegmentEditorWidget()
w.setMRMLScene(slicer.mrmlScene)
en = slicer.mrmlScene.AddNewNodeByClass('vtkMRMLSegmentEditorNode')
en.SetOverwriteMode(en.OverwriteNone)
w.setMRMLSegmentEditorNode(en)
w.setSegmentationNode(seg)
en.SetSelectedSegmentID(sid)
w.setActiveEffectByName('Islands')
e = w.activeEffect()
e.setParameter('Operation', 'REMOVE_SMALL_ISLANDS')
e.setParameter('MinimumSize', '24')
e.self().onApply()
w.setActiveEffect(None)
w = None
slicer.mrmlScene.RemoveNode(en)
# --- end of edit part ---
print('after', sizes(read(sid)[1]))
print(seg.GetName(), [s.GetNthSegment(i).GetName() for i in range(s.GetNumberOfSegments())])
```

**Pick the `Operation`** (parameter values are strings):
- `REMOVE_SMALL_ISLANDS`: keeps **every** component with at least `MinimumSize` voxels. Use it when the user gives a size limit. If components exactly at the limit should also go, add one to the limit.
- `KEEP_LARGEST_ISLAND`: keeps one component. Use it only when the user asks for the largest. Set `MinimumSize` to `'1'`.
- `SPLIT_ISLANDS_TO_SEGMENTS`: makes one segment per component of at least `MinimumSize` voxels.

**For smoothing, or a result in a new segment,** replace the edit part with this:

```python
L = slicer.vtkSlicerSegmentationsModuleLogic
lm, mask = read(sid)
# smoothing: standard deviation in mm divided by spacing in z, y, x order
result = ndimage.gaussian_filter(mask.astype(float), [1.5 / sp for sp in lm.GetSpacing()[::-1]]) >= 0.5
# components instead of smoothing:
# lab = ndimage.label(mask)[0]
# c = np.bincount(lab.ravel())
# c[0] = 0
# result = (c >= 24)[lab]      # size limit
# result = lab == c.argmax()   # largest only
out = slicer.vtkOrientedImageData()
out.DeepCopy(lm)
out.GetPointData().SetScalars(ns.numpy_to_vtk(result.astype(np.uint8).ravel(), deep=True))
target = sid   # new segment: target = s.AddEmptySegment('', 'MyNewSegment', [0.0, 0.5, 1.0])
L.SetBinaryLabelmapToSegment(out, seg, target, L.MODE_REPLACE)
print('result', int(result.sum()), int(read(target)[1].sum()))
```

Add a new segment only if the user asks for one.

**These do NOT work:**
- `vtk.vtkOrientedImageData`, or importing it from `vtkmodules`: it does not exist there. Use `slicer.vtkOrientedImageData`.
- `slicer.util.arrayFromSegmentBinaryLabelmap` without a reference volume: it fails with 'No reference volume is found'. Use `read` above.

**Before replying,** look at the printout:
- Small islands removed: `after` holds every `before` size that meets the limit, and no others. If only one is left but several met the limit, you used the wrong operation.
- Largest kept: exactly one size remains.
- Numpy edit: the two `result` numbers are equal.

When the printout is right, stop calling tools and tell the user those numbers.
