---
description: Use when the user wants segments created from intensity ranges (thresholds) of a volume, one segment per range
category: segment
sources: 12
---
Split the work into two scripts. The first runs once: load the volume with `slicer.util.loadVolume(path)`, set its name, print its ID. The second does everything else and is safe to rerun: fetch the volume with `slicer.util.getNode('MyVolume')`, remove any earlier segmentation with the same name, then build the segments. If the second script fails, fix it and rerun only that one.

Variables do not survive between calls, so each script must `import numpy as np` and read the array itself. Masks must be `uint8`; a boolean mask raises `Could not find a suitable VTK type for bool`. Write each mask with `slicer.util.updateSegmentBinaryLabelmapFromArray(mask, segNode, segId, volumeNode)`. Treat both range limits as inclusive unless the user says otherwise. Put all segments into one segmentation node.

These do NOT exist: `slicer.modules.volumes.logic().SetReferenceImageGeometryParameterFromVolumeNode`, `slicer.modules.segmentations.logic().CreateDefaultDisplayNodes`, `slicer.util.setReferenceImageGeometryFromVolumeNode`, `logic.updateSegmentBinaryLabelmapFromArray`, `import vtk.vtkSlicerSegmentationsModuleLogic`, `slicer.util.addSegmentation`. `SetBinaryLabelmapToSegment` does not accept a numpy array.

```python
import numpy as np
vol = slicer.util.getNode('MyVolume')
for old in slicer.util.getNodesByClass('vtkMRMLSegmentationNode'):
    if old.GetName() == 'MySegmentation':
        slicer.mrmlScene.RemoveNode(old)
arr = slicer.util.arrayFromVolume(vol)
print(arr.shape, float(arr.min()), float(arr.max()))
seg = slicer.mrmlScene.AddNewNodeByClass('vtkMRMLSegmentationNode', 'MySegmentation')
seg.CreateDefaultDisplayNodes()
seg.SetReferenceImageGeometryParameterFromVolumeNode(vol)
s = seg.GetSegmentation()
for name, lo, hi in [('MySegmentA', 10, 90), ('MySegmentB', 150, 250)]:
    sid = s.AddEmptySegment(name, name)
    mask = ((arr >= lo) & (arr <= hi)).astype(np.uint8)
    slicer.util.updateSegmentBinaryLabelmapFromArray(mask, seg, sid, vol)
    print(name, int(mask.sum()))
print({s.GetNthSegment(i).GetName(): int(slicer.util.arrayFromSegmentBinaryLabelmap(seg, s.GetNthSegmentID(i), vol).sum()) for i in range(s.GetNumberOfSegments())})
print([n.GetName() for n in slicer.util.getNodesByClass('vtkMRMLScalarVolumeNode')])
```

Before replying, confirm that every read-back count equals its mask sum, the segment names are the ones the user asked for, and the volume list contains only one copy of the volume. A count of zero usually means the range lies outside the printed min and max.
