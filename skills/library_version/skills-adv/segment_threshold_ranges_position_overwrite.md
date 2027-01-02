---
description: Use when the user wants ONE threshold segment with extra conditions: two intensity ranges in one segment (one segment that contains the voxels with intensity from a to b and also the voxels with intensity c or higher; voxels between these two ranges must not be in the segment), or a threshold segment added to an existing loaded segmentation that either may overlap the other segments (allow overlap, they must not lose voxels) or overwrites the other segments (its voxels are removed from them)
category: segment
sources: 299, 325, 326
---
Use these two scripts as they are. Change only the paths, the names, the numbers and the settings; keep every other line. Send script 1, and when its `LOADED` line comes back send script 2 right away.

```python
# script 1: only put the nodes in the scene
vol = slicer.util.loadVolume(r'C:\data\ct.nrrd')
vol.SetName('MyVolume')
segmentation_name = 'MySegmentation'   # the name the user gives the segmentation
segmentation_file = None      # None: create a new empty segmentation. Or the path of the segmentation file to load, r'C:\data\my.seg.nrrd'
if segmentation_file:
    seg = slicer.util.loadSegmentation(segmentation_file)
else:
    seg = slicer.mrmlScene.AddNewNodeByClass('vtkMRMLSegmentationNode')
    seg.CreateDefaultDisplayNodes()
    seg.SetReferenceImageGeometryParameterFromVolumeNode(vol)
seg.SetName(segmentation_name)
print('LOADED', vol.GetName(), seg.GetName(), [seg.GetSegmentation().GetSegment(i).GetName() for i in seg.GetSegmentation().GetSegmentIDs()])
```

```python
# script 2: send after the LOADED line; after an error fix and resend only this script
import vtk, numpy as np
segment_name = 'MySegment'
ranges = [(300, 800)]              # intensity ranges of the ONE segment, each with its two limits inclusive. Two ranges: [(0, 100), (1000, None)]; None = no limit
position_axis = None               # None, or 'R', 'A' or 'S' to keep only voxels whose center lies in a coordinate range (mm)
position_min = None                # for example 16 for "S = 16 mm or higher"
position_max = None                # for example 16 for "S = 16 mm or lower"
overwrite_other_segments = False   # False: allow overlap, the other segments keep all their voxels. True: the new voxels are removed from every other segment
vol = slicer.util.getNode('MyVolume')
seg = slicer.util.getNode(segmentation_name)   # the variable from script 1
s = seg.GetSegmentation()
arr = slicer.util.arrayFromVolume(vol)
mask = np.zeros(arr.shape, bool)
for low, high in ranges:
    mask |= (arr >= (arr.min() if low is None else low)) & (arr <= (arr.max() if high is None else high))
if position_axis:
    m = vtk.vtkMatrix4x4()
    vol.GetIJKToRASMatrix(m)
    k, j, i = np.indices(arr.shape)
    ras = np.stack([i, j, k, np.ones_like(i)], -1) @ slicer.util.arrayFromVTKMatrix(m).T
    coordinate = ras[..., 'RAS'.index(position_axis)]
    if position_min is not None:
        mask &= coordinate >= position_min
    if position_max is not None:
        mask &= coordinate <= position_max
sid = s.GetSegmentIdBySegmentName(segment_name)
if not sid:
    sid = s.AddEmptySegment('', segment_name)
if overwrite_other_segments:
    for other in s.GetSegmentIDs():
        if other != sid:
            kept = (slicer.util.arrayFromSegmentBinaryLabelmap(seg, other, vol) > 0) & ~mask
            slicer.util.updateSegmentBinaryLabelmapFromArray(kept.astype(np.uint8), seg, other, vol)
slicer.util.updateSegmentBinaryLabelmapFromArray(mask.astype(np.uint8), seg, sid, vol)
counts = {s.GetSegment(i).GetName(): int(slicer.util.arrayFromSegmentBinaryLabelmap(seg, i, vol).sum()) for i in s.GetSegmentIDs()}
print('DONE', segment_name, int(mask.sum()), 'voxels; all segments:', counts)
```

When the `DONE` line shows the segment with more than zero voxels the task is finished: reply with the printed numbers and do not run the script again. A count of zero means the ranges lie outside the volume's intensities; print `arr.min(), arr.max()`.

- "From 0 to 100 and also 1000 or higher" is one segment with `ranges = [(0, 100), (1000, None)]`, not two segments.
- "S = 16 mm or higher" is `position_axis = 'S'` and `position_min = 16`. R grows to the patient's right, A to the front, S upward.
- The segment is written with numpy, so the other segments stay as they are unless `overwrite_other_segments = True`.
