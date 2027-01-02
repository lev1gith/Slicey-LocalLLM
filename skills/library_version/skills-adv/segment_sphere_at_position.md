---
description: Use when the user wants a segment that contains the voxels of a volume inside a sphere (ball) or a box, given by a center position in RAS coordinates and a radius or a box size in mm; also for small sphere seeds; a segment that contains every voxel of the volume whose center lies within 5 mm of a RAS point
category: segment
sources: 43, 63, 149, 164, 194
---
Use these two scripts as they are. Change only the path, the names and the numbers; keep every other line. Send script 1, and when its `LOADED` line comes back send script 2 right away: no checking, listing or `dir()` calls in between.

```python
# script 1: only put the nodes in the scene
vol = slicer.util.loadVolume(r'C:\data\ct.nrrd')
vol.SetName('MyVolume')
seg = slicer.mrmlScene.AddNewNodeByClass('vtkMRMLSegmentationNode', 'MySegmentation')
seg.CreateDefaultDisplayNodes()
seg.SetReferenceImageGeometryParameterFromVolumeNode(vol)
print('LOADED', vol.GetName(), vol.GetID(), 'CREATED', seg.GetName(), seg.GetID())
```

```python
# script 2: send after the LOADED line; after an error fix and resend only this script
import vtk, numpy as np
vol = slicer.util.getNode('MyVolume')
seg = slicer.util.getNode('MySegmentation')
arr = slicer.util.arrayFromVolume(vol)
m = vtk.vtkMatrix4x4()
vol.GetIJKToRASMatrix(m)
M = slicer.util.arrayFromVTKMatrix(m)
k, j, i = np.indices(arr.shape)
ras = np.stack([i, j, k, np.ones_like(i)], -1) @ M.T
center = np.array([10.0, 20.0, 30.0])   # RAS position in mm
radius = 8.0                            # sphere radius in mm, or None for a box
box_size = (10.0, 12.0, 8.0)            # full size of the box in mm along R, A, S (used only when radius is None)
d = np.abs(ras[..., :3] - center)
if radius:
    mask = (np.linalg.norm(d, axis=-1) <= radius).astype(np.uint8)
else:
    mask = ((d[..., 0] <= box_size[0] / 2) & (d[..., 1] <= box_size[1] / 2) & (d[..., 2] <= box_size[2] / 2)).astype(np.uint8)
sid = seg.GetSegmentation().AddEmptySegment('MySegment', 'MySegment')
slicer.util.updateSegmentBinaryLabelmapFromArray(mask, seg, sid, vol)
print('DONE', seg.GetName(), sid, int(mask.sum()), 'voxels')
```

For a box instead of a sphere write `radius = None` and set `box_size`. `AddEmptySegment` is a method of `seg.GetSegmentation()`: `seg.AddEmptySegment` and `seg.AddSegment` do NOT exist.

For several spheres, repeat the `center`, `mask`, `sid` and `updateSegment...` lines once per segment in the same script. The mean intensity inside the sphere is `arr[mask > 0].mean()`; write it to a file with `with open(path, 'w') as f:` and `f.write(str(value))` on the next line.

When the result shows the `DONE` line with more than zero voxels, the task is finished: reply with the printed numbers and do not run the script again.

Pass the nodes `seg` and `vol` to `updateSegmentBinaryLabelmapFromArray`, never `seg.GetSegmentation()`. The array is indexed `[k, j, i]`, which the code above already handles.
