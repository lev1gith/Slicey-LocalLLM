---
description: Use when the user wants chosen islands of a segment kept, removed or moved: keep only the island that contains a point (island at a RAS position), keep the two or three largest islands, remove the largest island and keep all the smaller ones (the opposite of the usual cleanup), or take the largest island out and put it into a new segment of its own
category: segment
sources: 307, 308, 309, 311
---
Use these two scripts as they are. Change only the path, the names and the five settings at the top of script 2; keep every other line. Send script 1, and when its `LOADED` line comes back send script 2 right away.

```python
# script 1: only put the nodes in the scene
seg = slicer.util.loadSegmentation(r'C:\data\my.seg.nrrd')
seg.SetName('MySegmentation')      # if the user gives no name, keep this line as it is
print('LOADED', seg.GetName(), seg.GetID(), [seg.GetSegmentation().GetSegment(i).GetName() for i in seg.GetSegmentation().GetSegmentIDs()])
```

```python
# script 2: send after the LOADED line; after an error fix and resend only this script
import vtk, numpy as np
from scipy import ndimage
selection = 'largest'            # 'largest': the N largest islands. 'at_point': the island that contains the RAS point
number_of_largest = 1            # N for 'largest': 1 = the largest island, 2 = the two largest
point_ras = (0.0, 0.0, 0.0)      # used only with 'at_point'
action = 'CHOOSE'                # replace CHOOSE. 'keep': the segment keeps only the selected islands and every other island is removed (keep the largest, keep the two largest). 'remove': the selected islands are taken out, all others stay
moved_segment_name = None        # with 'remove': name of a NEW segment that gets the islands taken out, for example 'Main'. None: they are deleted
seg = slicer.util.getNode('MySegmentation')
s = seg.GetSegmentation()
sid = s.GetSegmentIdBySegmentName('MySegment')
grid = slicer.mrmlScene.AddNewNodeByClass('vtkMRMLLabelMapVolumeNode', 'TempGrid')
slicer.modules.segmentations.logic().ExportAllSegmentsToLabelmapNode(seg, grid, slicer.vtkSegmentation.EXTENT_REFERENCE_GEOMETRY)
mask = slicer.util.arrayFromSegmentBinaryLabelmap(seg, sid, grid) > 0
lab, n = ndimage.label(mask)
sizes = np.bincount(lab.ravel())[1:]
order = np.argsort(-sizes) + 1                     # island numbers, largest first
if selection == 'at_point':
    m = vtk.vtkMatrix4x4()
    grid.GetRASToIJKMatrix(m)
    i, j, k = [int(round(c)) for c in m.MultiplyPoint([point_ras[0], point_ras[1], point_ras[2], 1.0])[:3]]
    selected = mask & (lab == lab[k, j, i])
else:
    selected = mask & np.isin(lab, order[:number_of_largest])
others = mask & ~selected
result = selected if action == 'keep' else others
slicer.util.updateSegmentBinaryLabelmapFromArray(result.astype(np.uint8), seg, sid, grid)
if action == 'remove' and moved_segment_name:
    moved = s.GetSegmentIdBySegmentName(moved_segment_name)
    if not moved:
        moved = s.AddEmptySegment('', moved_segment_name)
    slicer.util.updateSegmentBinaryLabelmapFromArray(selected.astype(np.uint8), seg, moved, grid)
slicer.mrmlScene.RemoveNode(grid)
print('DONE', n, 'islands with sizes', sorted(sizes.tolist(), reverse=True), '; selected', int(selected.sum()), 'voxels; segment now has', int(result.sum()), 'voxels', [s.GetSegment(i).GetName() for i in s.GetSegmentIDs()])
```

| Request | settings |
|---|---|
| keep only the island at a point | `selection = 'at_point'`, `point_ras = (R, A, S)`, `action = 'keep'` |
| keep the two largest islands | `selection = 'largest'`, `number_of_largest = 2`, `action = 'keep'` |
| remove the largest island, keep the smaller ones | `selection = 'largest'`, `number_of_largest = 1`, `action = 'remove'` |
| move the largest island into a new segment `Main` | as the row above, and `moved_segment_name = 'Main'` |

When the `DONE` line is printed the segment is changed in the scene and the task is finished: reply with the printed numbers. Never run script 2 a second time; it would select islands of the already changed segment. `selected 0 voxels` with `'at_point'` means the point is not inside the segment: check the sign and order of the coordinates.

These do NOT exist: `slicer.util.arrayFromSegment`, `seg.KeepLargestIsland`, `s.GetSegmentBinaryLabelmap`.
