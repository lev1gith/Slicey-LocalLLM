---
description: Use when the user wants segments created from intensity ranges (thresholds) of a volume, one segment per range
category: segment
sources: 12
---
Load the volume once with `slicer.util.loadVolume(path)` and give it a name with `SetName`. Get the voxels with `slicer.util.arrayFromVolume(volumeNode)`. Build a mask with numpy. Write the mask into a segment with `slicer.util.updateSegmentBinaryLabelmapFromArray(mask, segNode, segId, volumeNode)`. You don't need the Segment Editor or VTK filters. Use the same volume for reading and writing so the mask lines up with the voxels.

Treat each range as inclusive (`>=` and `<=`) unless the user says otherwise. Put all segments in one segmentation node, one segment per range.

These do NOT exist: `slicer.util.loadNRRD`, `slicer.util.NodeImporter`, `slicer.util.addSegmentation`, `slicer.util.SegmentEditor`, `slicer.ScriptableModuleLogic`, `slicer.misc`, `segNode.SetLabel`, `segNode.AddSelectedSegmentFromThreshold`. `vtk.vtkThreshold` works on meshes, not on segments. `np.array(imageData)` does not return voxels. Don't open the volume file with `read_text_file`.

```python
import numpy as np
vol = slicer.util.loadVolume(path)
vol.SetName('MyVolume')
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
```

If the script fails after `loadVolume` has already run, don't load the file again. Get the existing volume with `slicer.util.getNode('MyVolume')` and continue from there. Before replying, check that each segment's read-back voxel count matches its mask sum and that the segment names are the ones the user asked for. A count of zero usually means the range lies outside the printed min and max.
