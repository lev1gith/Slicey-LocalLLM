---
description: Use when the user wants a segment deleted or removed from a segmentation (also the smaller or the larger of its segments), or a copy of a segment (the smaller, the larger, or a named one) put into another new segmentation
category: segment
sources: 161, 163
---
A label map file loaded as a segmentation has segments named `Segment_1`, `Segment_2`. Use these scripts as they are; change only the path and the names.

```python
# script 1: only load (a label map file is loaded with loadSegmentation too)
seg = slicer.util.loadSegmentation(r'C:\data\labels.nrrd')
seg.SetName('MySegmentation')
print('LOADED', seg.GetName())
```

```python
# script 2: send after the LOADED line
import SegmentStatistics
seg = slicer.util.getNode('MySegmentation')
s = seg.GetSegmentation()
logic = SegmentStatistics.SegmentStatisticsLogic()
logic.getParameterNode().SetParameter('Segmentation', seg.GetID())
logic.computeStatistics()
st = logic.getStatistics()
sizes = {sid: st[(sid, 'LabelmapSegmentStatisticsPlugin.voxel_count')] for sid in s.GetSegmentIDs()}
pick = min(sizes, key=sizes.get)           # the smaller one. larger: max(sizes, key=sizes.get). by name: s.GetSegmentIdBySegmentName('Segment_1')
print('SIZES', {s.GetSegment(i).GetName(): n for i, n in sizes.items()}, 'picked', s.GetSegment(pick).GetName())
s.RemoveSegment(pick)                      # DELETE the picked segment
print('DONE', [s.GetSegment(i).GetName() for i in s.GetSegmentIDs()])
```

**Copy instead of delete** (the loaded segmentation keeps all its segments): send this script 2 instead, once:

```python
import SegmentStatistics
seg = slicer.util.getNode('MySegmentation')
s = seg.GetSegmentation()
logic = SegmentStatistics.SegmentStatisticsLogic()
logic.getParameterNode().SetParameter('Segmentation', seg.GetID())
logic.computeStatistics()
st = logic.getStatistics()
sizes = {sid: st[(sid, 'LabelmapSegmentStatisticsPlugin.voxel_count')] for sid in s.GetSegmentIDs()}
pick = min(sizes, key=sizes.get)           # the smaller one; max(...) for the larger
other = slicer.mrmlScene.AddNewNodeByClass('vtkMRMLSegmentationNode', 'MyOther')
other.CreateDefaultDisplayNodes()
other.GetSegmentation().CopySegmentFromSegmentation(s, pick)
print('DONE copied', s.GetSegment(pick).GetName(), 'into', other.GetName(), '; source still has', [s.GetSegment(i).GetName() for i in s.GetSegmentIDs()])
```

When `DONE` is printed the task is finished: reply and do not run the script again.

These do NOT exist: `seg.RemoveSegment`, `s.DeleteSegment`, `s.CopySegment`, `slicer.modules.segmentations.logic().getStatistics`, `s.GetSegments()`.
