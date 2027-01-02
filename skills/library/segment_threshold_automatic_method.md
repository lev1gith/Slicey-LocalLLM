---
description: Use when the user wants a segment made with an automatic threshold, where a method chooses the threshold value itself: Otsu, Maximum entropy, Huang, IsoData, Kittler-Illingworth, Li, Moments, Renyi entropy, Shanbhag, Triangle, Yen or Intermodes; all voxels above (brighter than) or below (darker than) the automatic threshold go into the segment
category: segment
sources: 297, 298
---
The Threshold effect of the Segment Editor computes the automatic threshold. Use these two scripts as they are. Change only the path, the names and the two settings `method` and `side`. Send script 1, and when its `LOADED` line comes back send script 2 right away.

```python
# script 1: only put the nodes in the scene
vol = slicer.util.loadVolume(r'C:\data\image.nrrd')
vol.SetName('MyVolume')
seg = slicer.mrmlScene.AddNewNodeByClass('vtkMRMLSegmentationNode', 'MySegmentation')
seg.CreateDefaultDisplayNodes()
seg.SetReferenceImageGeometryParameterFromVolumeNode(vol)
print('LOADED', vol.GetName(), vol.GetID(), 'CREATED', seg.GetName(), seg.GetID())
```

```python
# script 2: send after the LOADED line; after an error fix and resend only this script
method = 'OTSU'      # 'OTSU', 'MAXIMUM_ENTROPY', 'HUANG', 'ISO_DATA', 'KITTLER_ILLINGWORTH', 'LI', 'MOMENTS', 'RENYI_ENTROPY', 'SHANBHAG', 'TRIANGLE', 'YEN', 'INTERMODES'
side = 'above'       # 'above': voxels above the automatic threshold (it is the lower limit); 'below': voxels below it (air, dark background)
segment_name = 'MySegment'
vol = slicer.util.getNode('MyVolume')
seg = slicer.util.getNode('MySegmentation')
s = seg.GetSegmentation()
sid = s.GetSegmentIdBySegmentName(segment_name)
if not sid:
    sid = s.AddEmptySegment('', segment_name)
w = slicer.qMRMLSegmentEditorWidget()
w.setMRMLScene(slicer.mrmlScene)
en = slicer.mrmlScene.AddNewNodeByClass('vtkMRMLSegmentEditorNode')
w.setMRMLSegmentEditorNode(en)
w.setSegmentationNode(seg)
w.setSourceVolumeNode(vol)
w.setCurrentSegmentID(sid)
w.setActiveEffectByName('Threshold')
e = w.activeEffect()
e.self().autoThreshold(method, 'SET_LOWER_MAX' if side == 'above' else 'SET_MIN_UPPER')
e.self().onApply()
low = e.doubleParameter('MinimumThreshold')
high = e.doubleParameter('MaximumThreshold')
w.setActiveEffect(None)
slicer.mrmlScene.RemoveNode(en)
voxels = int(slicer.util.arrayFromSegmentBinaryLabelmap(seg, sid, vol).sum())
print('DONE', method, side, 'threshold range', low, 'to', high, 'segment', segment_name, voxels, 'voxels', [s.GetSegment(i).GetName() for i in s.GetSegmentIDs()])
```

When the `DONE` line shows more than zero voxels the task is finished: reply with the threshold and the voxel count. Do not run the script again and do not compute the threshold a second way.

The result may also show a `TypeError ... UnitAwareProperty` text from Slicer's own widgets: that is harmless. `autoThreshold` is a method of `e.self()`, and `AddEmptySegment` of `seg.GetSegmentation()`: `slicer.util.autoThreshold` and `seg.AddEmptySegment` do NOT exist.
