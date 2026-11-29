---
description: Use when the user wants a label map volume loaded and one or more of its label values converted into segments that keep the label map's geometry
category: segment
sources: 17
---
Load a label map with `slicer.util.loadLabelVolume(path)`, which gives a `vtkMRMLLabelMapVolumeNode`. `loadVolume` would give a scalar volume instead. Print the values present with `np.unique` first.

`slicer.modules.segmentations.logic().ImportLabelmapToSegmentationNode(labelNode, segNode)` makes a segment from every non-zero value. To import a single value, clone the label map, keep only that value in the clone, import the clone, then remove the clone. Set the segmentation's reference geometry from the original label map. Rename the new segment afterwards.

These do NOT exist: `slicer.util.readLabelMapNode`, `slicer.util.LoadNrrd`, `slicer.util.loadNRRD`, `vtk.vtkNRRDReader`, `segNode.AddLabelMapGeometry`, `segment.SetLabelValue`. Don't clear the scene or remove the original label map.

```python
import numpy as np
lab = slicer.util.loadLabelVolume(path)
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

Run it as one script. Variables are lost between calls, so later calls must use `slicer.util.getNode(...)`. Before replying, confirm the segment count and name, and that the segment's voxel count equals the count of that label value.
