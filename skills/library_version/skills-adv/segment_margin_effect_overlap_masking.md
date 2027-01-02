---
description: Use when the user wants the Margin effect of the Segment Editor with masking settings: grow or shrink a segment in place while another overlapping segment must stay exactly as it is (allow overlap), grow only into an editable intensity range of an image (only into soft tissue, not into air), or a new segment that is the rim, the layer of some mm thickness just outside a segment (the voxels that growing would add)
category: segment
sources: 303, 304, 327
---
Send script 1, and when its `LOADED` line comes back send script 2 once.

```python
# script 1: only put the nodes in the scene
seg = slicer.util.loadSegmentation(r'C:\data\my.seg.nrrd')      # also for a label map file (.nrrd) loaded as a segmentation: the segments keep their names
seg.SetName('MySegmentation')
# vol = slicer.util.loadVolume(r'C:\data\ct.nrrd'); vol.SetName('MyVolume')     # only if the task names an image
print('LOADED', seg.GetName(), [seg.GetSegmentation().GetSegment(i).GetName() for i in seg.GetSegmentation().GetSegmentIDs()])
```
 Change only the names and the settings at the top; keep every other line.

```python
# script 2: send after the LOADED line; after an error fix and resend only this script
import numpy as np
from scipy import ndimage
segment_name = 'MySegment'       # the segment to grow or shrink
margin_mm = 3.0                  # positive grows, negative shrinks
volume_name = None               # name of the loaded image; needed only for intensity_range
intensity_range = None           # None, or (0, None): grow only into voxels of the image with intensity 0 or higher; (low, high) for a range
new_segment_name = None          # None: change the segment in place. A name: the segment stays unchanged and the result becomes a NEW segment
rim_only = False                 # with new_segment_name: True keeps only the added layer (the rim just outside the segment, without its own voxels)
seg = slicer.util.getNode('MySegmentation')
s = seg.GetSegmentation()
grid = slicer.mrmlScene.AddNewNodeByClass('vtkMRMLLabelMapVolumeNode', 'TempGrid')
slicer.modules.segmentations.logic().ExportAllSegmentsToLabelmapNode(seg, grid, slicer.vtkSegmentation.EXTENT_REFERENCE_GEOMETRY)
ref = slicer.util.getNode(volume_name) if volume_name else grid
source = s.GetSegmentIdBySegmentName(segment_name)
original = slicer.util.arrayFromSegmentBinaryLabelmap(seg, source, ref) > 0
spacing = ref.GetSpacing()[::-1]
if margin_mm > 0:
    result = ndimage.distance_transform_edt(~original, sampling=spacing) <= margin_mm
else:
    result = ndimage.distance_transform_edt(original, sampling=spacing) > -margin_mm
if intensity_range:
    image = slicer.util.arrayFromVolume(ref)
    allowed = (image >= intensity_range[0]) if intensity_range[1] is None else ((image >= intensity_range[0]) & (image <= intensity_range[1]))
    result = original | (result & allowed)
if rim_only:
    result = result & ~original
target = source
if new_segment_name:
    target = s.GetSegmentIdBySegmentName(new_segment_name) or s.AddEmptySegment('', new_segment_name)
slicer.util.updateSegmentBinaryLabelmapFromArray(result.astype(np.uint8), seg, target, ref)   # the other segments stay exactly as they are (overlap allowed)
counts = {s.GetSegment(i).GetName(): int(slicer.util.arrayFromSegmentBinaryLabelmap(seg, i, ref).sum()) for i in s.GetSegmentIDs()}
slicer.mrmlScene.RemoveNode(grid)
print('DONE margin', margin_mm, 'mm:', segment_name, int(original.sum()), '->', int(result.sum()), 'voxels; all segments:', counts)
```

| Request | settings |
|---|---|
| grow `B` by 3 mm in place, `A` overlaps and must not change | `segment_name = 'B'`, `margin_mm = 3.0` |
| grow by 3 mm only where the image is 0 or higher | also `volume_name = 'MyVolume'`, `intensity_range = (0, None)` |
| new segment `Rim`: the 2 mm layer just outside `Segment_1` | `segment_name = 'Segment_1'`, `margin_mm = 2.0`, `new_segment_name = 'Rim'`, `rim_only = True` |

When the `DONE` line is printed the task is finished: reply with the printed voxel counts. Never run the script a second time; the segment would grow again. The result may also show a `TypeError ... UnitAwareProperty` text from Slicer's own widgets: that is harmless.
