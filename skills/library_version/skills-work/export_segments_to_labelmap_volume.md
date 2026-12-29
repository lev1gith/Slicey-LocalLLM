---
description: Use when the user wants some or all segments of a segmentation exported or converted into a label map volume node in the scene
category: export
sources: esc-0011
---
Don't build the label map volume yourself. Create an empty `vtkMRMLLabelMapVolumeNode` with the name the user wants, then let the segmentations module logic fill it. The logic sets the voxels, spacing, origin and directions. The segmentation itself stays unchanged.

- Selected segments: `slicer.modules.segmentations.logic().ExportSegmentsToLabelmapNode(segNode, ids, labelNode)`. `ids` must be a `vtk.vtkStringArray` of segment **IDs**. A Python list or segment names will not work. Get each ID with `s.GetSegmentIdBySegmentName(name)`, where `s = segNode.GetSegmentation()`. An empty ID means the name is wrong, so print the existing names and IDs first.
- All segments: `ExportAllSegmentsToLabelmapNode(segNode, labelNode)`.
- Only visible segments: `ExportVisibleSegmentsToLabelmapNode(segNode, labelNode)`.
- To put the label map on the same grid as a volume, pass that volume as the 4th argument: `ExportSegmentsToLabelmapNode(segNode, ids, labelNode, volumeNode)`.
- Each exported segment gets its own label value (1, 2, ... in order). All of these functions return `True` on success.

These do NOT exist or don't work: `labelNode.SetDimensions`, `labelNode.SetImageSpacing`, `labelNode.SetBinaryLabelmap`, `segNode.GetReferenceImageGeometryParameterFromVolumeNode`, `vtk.vtkOrientedImageData`, `slicer.util.exportSegmentToLabelmap`.

Load the segmentation file in a first script of its own that prints a `LOADED` line; the script below is the second one. To write the label map to a file afterwards, call `slicer.util.saveNode(lab, outPath)`.

```python
import vtk, numpy as np
seg = slicer.util.getNode('MySegmentation')
s = seg.GetSegmentation()
print([(i, s.GetSegment(i).GetName()) for i in s.GetSegmentIDs()])
lab = slicer.mrmlScene.AddNewNodeByClass('vtkMRMLLabelMapVolumeNode', 'MyLabelmap')
print('CREATED', lab.GetName())
ids = vtk.vtkStringArray()
ids.InsertNextValue(s.GetSegmentIdBySegmentName('MySegment'))
ok = slicer.modules.segmentations.logic().ExportSegmentsToLabelmapNode(seg, ids, lab)
a = slicer.util.arrayFromVolume(lab)
print(ok, lab.GetName(), lab.GetClassName(), a.shape, np.unique(a, return_counts=True), lab.GetSpacing())
print(s.GetNumberOfSegments(), [n.GetName() for n in slicer.util.getNodesByClass('vtkMRMLLabelMapVolumeNode')])
```

When the result shows `ok` is `True` and the array has non-zero voxels, the task is finished: reply. If the script failed after its `CREATED` line, the label map node exists: get it with `slicer.util.getNode` instead of creating it again.
