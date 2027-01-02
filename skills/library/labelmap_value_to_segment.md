---
description: Use when the user wants a label map volume loaded and one or more of its label values turned into segments that keep the label map's geometry (load a file as a labelmap, create a segmentation from label value 1, name the resulting segment, preserve the labelmap geometry)
category: segment
sources: 17
---
Load the label map once with `slicer.util.loadLabelVolume(r'C:\data\file.nrrd')`; it returns a `vtkMRMLLabelMapVolumeNode`. Print the values it contains with `np.unique` before choosing one.

`slicer.modules.segmentations.logic().ImportLabelmapToSegmentationNode(labelNode, segNode)` creates one segment per non-zero value, named after that value. To import just one value: clone the label map, keep only that value in the clone, import the clone, delete the clone, and rename segment 0. The import already creates the segment, so do not call `AddEmptySegment` afterwards; that leaves an extra empty segment. Pass nodes, not IDs, to `SetReferenceImageGeometryParameterFromVolumeNode`. Do not clear the scene or remove the original label map.

These do NOT exist: `slicer.util.readLabelMapNode`, `vtk.vtkNRRDReader`, `labelNode.GetLabelMapData()`, `segment.SetLabelValue`, `SegmentStatisticsLogic.computeStatisticsFromLabelMap`.

```python
# script 1: only put the nodes in the scene
lab = slicer.util.loadLabelVolume(r'C:\data\file.nrrd')
lab.SetName('MyLabels')
print('LOADED', lab.GetName(), lab.GetID())
```

```python
# script 2: send after the LOADED line; after an error fix and resend only this script
import numpy as np
lab = slicer.util.getNode('MyLabels')
arr = slicer.util.arrayFromVolume(lab)
print(lab.GetName(), lab.GetClassName(), np.unique(arr).tolist())
value = 3
tmp = slicer.modules.volumes.logic().CloneVolume(slicer.mrmlScene, lab, 'tmpLabel')
slicer.util.updateVolumeFromArray(tmp, (arr == value).astype(arr.dtype))
seg = slicer.mrmlScene.AddNewNodeByClass('vtkMRMLSegmentationNode', 'MySegmentation')
seg.SetReferenceImageGeometryParameterFromVolumeNode(lab)
seg.CreateDefaultDisplayNodes()
ok = slicer.modules.segmentations.logic().ImportLabelmapToSegmentationNode(tmp, seg)
slicer.mrmlScene.RemoveNode(tmp)
s = seg.GetSegmentation()
s.GetNthSegment(0).SetName('MySegment')
m = slicer.util.arrayFromSegmentBinaryLabelmap(seg, s.GetNthSegmentID(0), lab)
print(ok, s.GetNumberOfSegments(), s.GetNthSegment(0).GetName(), int(m.sum()), int((arr == value).sum()))
```

When the second result shows `True`, the task is finished. Before replying, confirm there is exactly one segment, it has the name the user asked for, and its voxel count equals the number of voxels with that label value.
