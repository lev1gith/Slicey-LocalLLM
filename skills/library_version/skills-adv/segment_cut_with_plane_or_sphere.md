---
description: Use when the user wants an existing segment cut or split by position: cut with a plane (axial S = value, sagittal R = value or coronal A = value) and keep only the part above or below it, erase the other part, split a segment into two new segments such as left and right halves, or cut a spherical hole (remove from the segment every voxel whose center is within a radius of a position)
category: segment
sources: 321, 322, 323
---
Load the segmentation in a first script of its own (`seg = slicer.util.loadSegmentation(path)`, `seg.SetName('MySegmentation')`, `print('LOADED', seg.GetName())`; if the user gives no name keep the `SetName` line with this name). Then send this script once. Change only the names and the settings at the top; keep every other line.

```python
# script 2: send after the LOADED line; after an error fix and resend only this script
import vtk, numpy as np
segment_name = 'MySegment'
plane_axis = 'S'                     # 'R' (sagittal plane), 'A' (coronal plane) or 'S' (axial plane)
plane_position = 30.0                # where the plane lies on that axis
sphere_center = (0.0, 0.0, 0.0)      # (R, A, S)
sphere_radius = 8.0
keep_part = 'greater'                # the segment itself keeps only this part: 'greater' (above the plane), 'less' (below the plane), 'outside_sphere' (spherical hole), 'inside_sphere'. None: the segment stays unchanged
new_segments = []                    # NEW segments made from parts, the segment stays as it is: [('MyRight', 'greater'), ('MyLeft', 'less')]
seg = slicer.util.getNode('MySegmentation')
s = seg.GetSegmentation()
sid = s.GetSegmentIdBySegmentName(segment_name)
grid = slicer.mrmlScene.AddNewNodeByClass('vtkMRMLLabelMapVolumeNode', 'TempGrid')
slicer.modules.segmentations.logic().ExportAllSegmentsToLabelmapNode(seg, grid, slicer.vtkSegmentation.EXTENT_REFERENCE_GEOMETRY)
mask = slicer.util.arrayFromSegmentBinaryLabelmap(seg, sid, grid) > 0
m = vtk.vtkMatrix4x4()
grid.GetIJKToRASMatrix(m)
ras = (np.stack([*np.indices(mask.shape)[::-1], np.ones(mask.shape)], -1) @ slicer.util.arrayFromVTKMatrix(m).T)[..., :3]     # position of every voxel center
coordinate = ras[..., 'RAS'.index(plane_axis)]
distance = np.linalg.norm(ras - np.array(sphere_center), axis=-1)
parts = {'greater': mask & (coordinate > plane_position), 'less': mask & (coordinate < plane_position),
         'outside_sphere': mask & (distance > sphere_radius), 'inside_sphere': mask & (distance <= sphere_radius)}
if keep_part:
    slicer.util.updateSegmentBinaryLabelmapFromArray(parts[keep_part].astype(np.uint8), seg, sid, grid)
for new_name, part in new_segments:
    new_id = s.GetSegmentIdBySegmentName(new_name)
    if not new_id:
        new_id = s.AddEmptySegment('', new_name)
    slicer.util.updateSegmentBinaryLabelmapFromArray(parts[part].astype(np.uint8), seg, new_id, grid)
counts = {s.GetSegment(i).GetName(): int(slicer.util.arrayFromSegmentBinaryLabelmap(seg, i, grid).sum()) for i in s.GetSegmentIDs()}
slicer.mrmlScene.RemoveNode(grid)
print('DONE', segment_name, 'had', int(mask.sum()), 'voxels; voxels per segment now:', counts)
```

| Request | settings |
|---|---|
| cut `B` with the axial plane S = 30, keep the part above | `plane_axis = 'S'`, `plane_position = 30.0`, `keep_part = 'greater'`, `new_segments = []` |
| split `A` at R = -12 into new segments `A Right` (R greater) and `A Left` (R less), keep `A` | `plane_axis = 'R'`, `plane_position = -12.0`, `keep_part = None`, `new_segments = [('A Right', 'greater'), ('A Left', 'less')]` |
| remove from `A` everything within a radius of 8 around a position (spherical hole) | `sphere_center = (R, A, S)`, `sphere_radius = 8.0`, `keep_part = 'outside_sphere'`, `new_segments = []` |

R grows toward the patient's right, A toward the front, S upward: "above the plane S = 30" is `'greater'`, "right of R = -12" is `'greater'`.

When the `DONE` line is printed the task is finished: reply with the printed voxel counts and do not run the script again. The other segments are not changed. The array of a segment is `slicer.util.arrayFromSegmentBinaryLabelmap(seg, segmentId, grid)`; `s.GetSegmentBinaryLabelmap` and `slicer.util.arrayFromSegment` do NOT exist.
