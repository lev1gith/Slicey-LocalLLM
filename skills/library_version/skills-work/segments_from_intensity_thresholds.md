---
description: Use when the user wants segments created from intensity ranges (thresholds) of a volume, one segment per range
category: segment
sources: 11, 12
---
Use these two scripts as they are. Change only the path, the names and the numbers; keep every other line. Send script 1, and when its `LOADED` line comes back send script 2 right away: no checking, listing or `dir()` calls in between.

```python
# script 1: only put the nodes in the scene
vol = slicer.util.loadVolume(r'C:\data\ct.nrrd')
vol.SetName('MyVolume')
seg = slicer.mrmlScene.AddNewNodeByClass('vtkMRMLSegmentationNode', 'MySegmentation')
seg.CreateDefaultDisplayNodes()
seg.SetReferenceImageGeometryParameterFromVolumeNode(vol)
print('LOADED', vol.GetName(), vol.GetID(), 'CREATED', seg.GetName(), seg.GetID())
```

```python
# script 2: send after the LOADED line; after an error fix and resend only this script
import numpy as np
vol = slicer.util.getNode('MyVolume')
seg = slicer.util.getNode('MySegmentation')
arr = slicer.util.arrayFromVolume(vol)
for name, lo, hi in [('MySegmentA', 10, 90), ('MySegmentB', 150, 250)]:   # one entry per segment; both limits are included
    sid = seg.GetSegmentation().AddEmptySegment(name, name)
    mask = ((arr >= lo) & (arr <= hi)).astype(np.uint8)
    slicer.util.updateSegmentBinaryLabelmapFromArray(mask, seg, sid, vol)
    print('DONE', name, int(mask.sum()), 'voxels')
```

When the result shows a `DONE` line for every segment, the task is finished: reply with the printed numbers and do not run the script again. A count of zero means the range lies outside the volume's intensities; print `arr.min(), arr.max()`.

Put all segments into the one segmentation node. Pass the nodes `seg` and `vol` to `updateSegmentBinaryLabelmapFromArray`, never `seg.GetSegmentation()`. The mask must be `uint8`, not bool. These do NOT exist: `slicer.util.setReferenceImageGeometryFromVolumeNode`, `slicer.util.addSegmentation`, `import vtk.vtkSlicerSegmentationsModuleLogic`.
