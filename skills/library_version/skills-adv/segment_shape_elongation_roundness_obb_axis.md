---
description: Use when the user wants a shape measure of one segment from Segment Statistics written to a file: elongation, flatness, roundness (how round it is), the oriented bounding box side lengths (longest to shortest), or the direction of the longest principal axis as a unit vector
category: measure
sources: 349, 350, 351, 352
---
Use these two scripts as they are; change only the path, the names, the `wanted` list and the file path. The shape measures are switched off by default, so the `for measure` loop that enables them is needed.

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
sid = seg.GetSegmentation().GetSegmentIdBySegmentName('MySegment')
logic = SegmentStatistics.SegmentStatisticsLogic()
pn = logic.getParameterNode()
pn.SetParameter('Segmentation', seg.GetID())
for measure in ['elongation', 'flatness', 'roundness', 'obb_diameter_mm', 'principal_moments', 'principal_axis_x', 'principal_axis_y', 'principal_axis_z']:
    pn.SetParameter('LabelmapSegmentStatisticsPlugin.' + measure + '.enabled', 'True')
logic.computeStatistics()
st = logic.getStatistics()

def get(measure):
    return st[(sid, 'LabelmapSegmentStatisticsPlugin.' + measure)]

moments = list(get('principal_moments'))
axes = [get('principal_axis_x'), get('principal_axis_y'), get('principal_axis_z')]
results = {'elongation': [get('elongation')],
           'flatness': [get('flatness')],
           'roundness': [get('roundness')],
           'obb_sides_longest_first': sorted(get('obb_diameter_mm'), reverse=True),      # three side lengths in mm
           'longest_axis': list(axes[moments.index(max(moments))]),                       # unit vector R, A, S
           'shortest_axis': list(axes[moments.index(min(moments))])}
wanted = ['CHOOSE']          # replace CHOOSE with the keys of results the user asked for, in the order asked, such as 'elongation', 'flatness' or 'longest_axis'
with open(r'C:\data\out\result.txt', 'w') as f:
    for w in wanted:
        f.write(' '.join(str(x) for x in results[w]) + '\n')
print('DONE written', [(w, results[w]) for w in wanted])
```

When `DONE` is printed the file is written: reply with the numbers and do not run it again.

Statistics are read with a tuple key, `st[(sid, 'LabelmapSegmentStatisticsPlugin.elongation')]`. These do NOT exist: `s.GetSegmentStatistics`, `slicer.modules.segmentstatistics.logic().GetSegmentStatistics`, `s.GetMaskArray`, `s.GetSegmentNode`, `seg.GetReferenceImage`, `segment.GetPrincipalAxes`.
