---
description: Use when the user wants a segment that contains the voxels of a volume inside a sphere, given by a center position in RAS coordinates and a radius or distance in mm
category: segment
sources: 43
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
mask = (np.linalg.norm(ras[..., :3] - center, axis=-1) <= 8.0).astype(np.uint8)   # radius in mm
sid = seg.GetSegmentation().AddEmptySegment('MySegment', 'MySegment')
slicer.util.updateSegmentBinaryLabelmapFromArray(mask, seg, sid, vol)
print('DONE', seg.GetName(), sid, int(mask.sum()), 'voxels')
```

When the result shows the `DONE` line with more than zero voxels, the task is finished: reply with the printed numbers and do not run the script again.

Pass the nodes `seg` and `vol` to `updateSegmentBinaryLabelmapFromArray`, never `seg.GetSegmentation()`. The array is indexed `[k, j, i]`, which the code above already handles.
