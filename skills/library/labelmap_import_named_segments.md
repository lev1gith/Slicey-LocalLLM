---
description: Use when the user wants a label map volume imported into a new segmentation with all its label values and the segments named: label value 1 becomes one name, label value 2 another name
category: segment
sources: 338
---
Use these two scripts as they are. Change only the path, the names and the `names` setting; keep every other line. The label map file is loaded with `slicer.util.loadLabelVolume` because the user wants it as a label map volume.

```python
# script 1: only put the nodes in the scene
lab = slicer.util.loadLabelVolume(r'C:\data\labels.nrrd')
lab.SetName('MyLabels')
print('LOADED', lab.GetName(), lab.GetClassName(), lab.GetID())
```

```python
# script 2: send after the LOADED line; after an error fix and resend only this script
import numpy as np
names = {1: 'MyFirst', 2: 'MySecond'}       # label value: name of the segment made from it
lab = slicer.util.getNode('MyLabels')
seg = slicer.mrmlScene.AddNewNodeByClass('vtkMRMLSegmentationNode', 'MySegmentation')
seg.CreateDefaultDisplayNodes()
seg.SetReferenceImageGeometryParameterFromVolumeNode(lab)
ok = slicer.modules.segmentations.logic().ImportLabelmapToSegmentationNode(lab, seg)     # one segment per label value
s = seg.GetSegmentation()
for sid in s.GetSegmentIDs():
    segment = s.GetSegment(sid)
    segment.SetName(names.get(segment.GetLabelValue(), segment.GetName()))
arr = slicer.util.arrayFromVolume(lab)
print('DONE', ok, seg.GetName(), [(s.GetSegment(i).GetLabelValue(), s.GetSegment(i).GetName(), int((arr == s.GetSegment(i).GetLabelValue()).sum())) for i in s.GetSegmentIDs()])
```

When the `DONE` line shows `True` and every label value with its new name and voxel count, the task is finished: reply with that list and do not run the script again (it would add a second segmentation).

The import creates the segments itself: do not call `AddEmptySegment`. The label map volume stays in the scene unchanged; do not remove it. These do NOT exist: `slicer.util.loadLabelmap`, `segment.SetLabelValue`, `labelNode.GetLabelMapData()`, `seg.ImportLabelmap`.
