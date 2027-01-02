---
description: Use when the user wants a threshold segment limited by position: only the voxels in an intensity range whose center is above, below or at a coordinate (S = 16 mm or higher, upper half, below S, left or right of R, anterior of A); voxels on the other side of the coordinate stay out of the segment
category: segment
sources: 300
---
Use these two scripts as they are. Change only the path, the names and the numbers; keep every other line. Send script 1, and when its `LOADED` line comes back send script 2 right away.

```python
# script 1: only put the nodes in the scene
vol = slicer.util.loadVolume(r'C:\data\ct.nrrd')
vol.SetName('MyVolume')
seg = slicer.mrmlScene.AddNewNodeByClass('vtkMRMLSegmentationNode', 'MySegmentation')
seg.CreateDefaultDisplayNodes()
seg.SetReferenceImageGeometryParameterFromVolumeNode(vol)
print('LOADED', vol.GetName(), seg.GetName())
```

```python
# script 2: send after the LOADED line; after an error fix and resend only this script
import vtk, numpy as np
segment_name = 'MySegment'
low, high = 150, 900               # intensity range, both limits inclusive
axis = 'A'                         # the coordinate the user names: 'R', 'A' or 'S'
keep = 'higher'                    # 'higher': keep voxels whose center is at limit_mm or higher (above); 'lower': at limit_mm or lower (below)
limit_mm = 5.0                     # the coordinate value in mm, such as 16 for "S = 16 mm"
vol = slicer.util.getNode('MyVolume')
seg = slicer.util.getNode('MySegmentation')
arr = slicer.util.arrayFromVolume(vol)
m = vtk.vtkMatrix4x4()
vol.GetIJKToRASMatrix(m)
k, j, i = np.indices(arr.shape)
coordinate = (np.stack([i, j, k, np.ones_like(i)], -1) @ slicer.util.arrayFromVTKMatrix(m).T)[..., 'RAS'.index(axis)]
mask = (arr >= low) & (arr <= high) & ((coordinate >= limit_mm) if keep == 'higher' else (coordinate <= limit_mm))
sid = seg.GetSegmentation().AddEmptySegment('', segment_name)
slicer.util.updateSegmentBinaryLabelmapFromArray(mask.astype(np.uint8), seg, sid, vol)
print('DONE', segment_name, int(mask.sum()), 'voxels of', int(((arr >= low) & (arr <= high)).sum()), 'in the intensity range; axis', axis, keep, limit_mm)
```

When `DONE` is printed the segment exists: reply and do not run it again. The first count is smaller than the second when the position limit removed voxels.

These do NOT exist: a position option of the Threshold effect, `segment.SetBounds`, `seg.CropSegment`.
