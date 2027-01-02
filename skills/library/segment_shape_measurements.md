---
description: Use when the user wants a size or shape measurement of segments that needs no image: which of the segments of a loaded segmentation is the largest or smallest (the name of the largest segment written to a file), the volume or voxel count of a segment, its centroid (center) as numbers, or its longest diameter (Feret diameter), written to a text file
category: measure
sources: 176, 177, 178
---
Use these two scripts as they are; change only the path, the segment name, the wanted measure and the file path.

```python
# script 1: only load
seg = slicer.util.loadSegmentation(r'C:\data\my.seg.nrrd')
seg.SetName('MySegmentation')
print('LOADED', seg.GetName(), [seg.GetSegmentation().GetSegment(i).GetName() for i in seg.GetSegmentation().GetSegmentIDs()])
```

```python
# script 2: send after the LOADED line
import SegmentStatistics
seg = slicer.util.getNode('MySegmentation')
s = seg.GetSegmentation()
logic = SegmentStatistics.SegmentStatisticsLogic()
pn = logic.getParameterNode()
pn.SetParameter('Segmentation', seg.GetID())
pn.SetParameter('LabelmapSegmentStatisticsPlugin.feret_diameter_mm.enabled', 'True')
pn.SetParameter('LabelmapSegmentStatisticsPlugin.centroid_ras.enabled', 'True')
logic.computeStatistics()
st = logic.getStatistics()
sid = s.GetSegmentIdBySegmentName('MySegment')
largest = max(s.GetSegmentIDs(), key=lambda i: st[(i, 'LabelmapSegmentStatisticsPlugin.voxel_count')])     # min(...) for the smallest
c = st[(sid, 'LabelmapSegmentStatisticsPlugin.centroid_ras')]
results = {'feret': str(st[(sid, 'LabelmapSegmentStatisticsPlugin.feret_diameter_mm')]),
           'volume_mm3': str(st[(sid, 'LabelmapSegmentStatisticsPlugin.volume_mm3')]),
           'voxels': str(st[(sid, 'LabelmapSegmentStatisticsPlugin.voxel_count')]),
           'centroid': str(c[0]) + ' ' + str(c[1]) + ' ' + str(c[2]),
           'largest_name': s.GetSegment(largest).GetName()}
with open(r'C:\data\out\result.txt', 'w') as f:
    wanted = 'CHOOSE'               # replace CHOOSE with what was asked for: 'feret', 'volume_mm3', 'voxels', 'centroid' or 'largest_name' (name of the largest segment)
    f.write(results[wanted])
print('DONE written', wanted, results[wanted], '| all:', results)
```

When `DONE` is printed the file is written: reply with the value and do not run it again.

These do NOT exist: `s.GetSegmentNode`, `s.GetSegments()`, `segment.GetMaskArray()`, `s.GetSegmentStatistics`, `slicer.modules.segmentation` (the module is `segmentations`).
