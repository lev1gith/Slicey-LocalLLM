---
description: Use when the user wants segments combined with a logical operation: union (merge), intersection (the region where two segments overlap), subtract one segment from another, a new segment holding the voxels that are in exactly one of two segments (in A or in B but not in both, exclusive or; A and B stay as they are), invert a segment (everything not in it), only the part of a threshold that is inside a segment; or wants the overlap volume or the Dice similarity coefficient of two segments; or a copy (duplicate, backup) of a segment; for example add a third segment named Combined that covers the union of the two segments and keep the two original segments unchanged
category: segment
sources: 75, 77, 154, 155, 158, 169, 190, 191, 313
---
Read each segment as a true/false array on one common grid, combine the arrays with numpy, and write the result into a new or an existing segment. Segments that overlap are read correctly this way. Load in a first script of its own (`seg = slicer.util.loadSegmentation(path)`, `seg.SetName('MySegmentation')`, and the volume if one is needed, then `print('LOADED')`). Script 2 starts with `getNode`; variables of script 1 are gone:

```python
# script 2: send after the LOADED line
import numpy as np
seg = slicer.util.getNode('MySegmentation')
s = seg.GetSegmentation()
grid = slicer.mrmlScene.AddNewNodeByClass('vtkMRMLLabelMapVolumeNode', 'TempGrid')
slicer.modules.segmentations.logic().ExportAllSegmentsToLabelmapNode(seg, grid, slicer.vtkSegmentation.EXTENT_REFERENCE_GEOMETRY)
a = slicer.util.arrayFromSegmentBinaryLabelmap(seg, s.GetSegmentIdBySegmentName('A'), grid) > 0
b = slicer.util.arrayFromSegmentBinaryLabelmap(seg, s.GetSegmentIdBySegmentName('B'), grid) > 0     # for 'invert' leave this line as it is or write b = a
operation = 'CHOOSE'            # replace CHOOSE: 'intersection' (overlap), 'union', 'subtract' (A without B), 'xor' (in A or in B but not in both) or 'invert' (everything that is not A)
mask = {'intersection': a & b, 'union': a | b, 'subtract': a & ~b, 'xor': a ^ b, 'invert': ~a}[operation]
new_name = 'CHOOSE'      # replace CHOOSE: the name of the NEW segment that gets the result, or None (no quotes) to change segment A itself (subtract B from A, remove from A)
sid = s.GetSegmentIdBySegmentName(new_name if new_name else 'A')
if not sid:
    sid = s.AddEmptySegment('', new_name)
slicer.util.updateSegmentBinaryLabelmapFromArray(mask.astype(np.uint8), seg, sid, grid)
mm3 = grid.GetSpacing()[0] * grid.GetSpacing()[1] * grid.GetSpacing()[2]
print('A', int(a.sum()), 'B', int(b.sum()), 'overlap voxels', int((a & b).sum()), 'overlap mm3', (a & b).sum() * mm3,
      'Dice', 2.0 * (a & b).sum() / (a.sum() + b.sum()))
slicer.mrmlScene.RemoveNode(grid)
print('DONE', [s.GetSegment(i).GetName() for i in s.GetSegmentIDs()], 'result voxels', int(mask.sum()))
```

- Only a number is asked (overlap volume, Dice): delete the `new_name` line and the four lines from `sid = ` to `updateSegmentBinaryLabelmapFromArray`; no segment is added. Write the printed number to the file the user named: `with open(path, 'w') as f:` and `f.write(str(value))` on the next line.
- "Subtract B from A" and "remove from A" change A itself: `new_name = None`. A result segment with a name of its own keeps A and B: `new_name = 'that name'`. Never add a second segment named like an existing one.
**Intensity condition inside a segment** (voxels of an image with intensity in a range that lie inside segment A, as a new segment): load the volume and the segmentation in script 1, then send this script 2 instead:

```python
import numpy as np
vol = slicer.util.getNode('MyVolume')
seg = slicer.util.getNode('MySegmentation')
s = seg.GetSegmentation()
a = slicer.util.arrayFromSegmentBinaryLabelmap(seg, s.GetSegmentIdBySegmentName('A'), vol) > 0
arr = slicer.util.arrayFromVolume(vol)
mask = (arr >= 300) & (arr <= 800) & a
sid = s.AddEmptySegment('', 'MyResult')
slicer.util.updateSegmentBinaryLabelmapFromArray(mask.astype(np.uint8), seg, sid, vol)
print('DONE', [s.GetSegment(i).GetName() for i in s.GetSegmentIDs()], 'A', int(a.sum()), 'result voxels', int(mask.sum()))
```

`s.GetSegmentBinaryLabelmap` does NOT exist; the array of a segment is `slicer.util.arrayFromSegmentBinaryLabelmap(seg, segmentId, vol)`.

When `DONE` is printed the task is finished: reply; running it again would add a second result segment.

**Copy of one segment:**

```python
seg = slicer.util.getNode('MySegmentation')
s = seg.GetSegmentation()
copy = slicer.vtkSegment()
copy.DeepCopy(s.GetSegment(s.GetSegmentIdBySegmentName('MySegment')))
copy.SetName('MySegment Copy')
s.AddSegment(copy)
print('DONE', [s.GetSegment(i).GetName() for i in s.GetSegmentIDs()])
```
