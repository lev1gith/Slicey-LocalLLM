---
description: Use when the user wants numbers measured from the voxel intensities of a volume and written to a file: the intensity at a RAS position or at the points of a point list, the mean inside a box or ROI or of the voxels above a threshold, how many voxels have each value, or what percentage of the voxels lies in an intensity range
category: measure
sources: 179, 184, 185, 186, 195, 196
---
Load the volume in a first script of its own (and create a markup the user names, see `create_markups_nodes`). Then measure with numpy in one script and write the result with plain Python `open`. Keep only the measurement that was asked for.

```python
# script 2: send after the LOADED line
import vtk, numpy as np
vol = slicer.util.getNode('MyVolume')
arr = slicer.util.arrayFromVolume(vol)            # indexed [k, j, i]
m = vtk.vtkMatrix4x4()
vol.GetRASToIJKMatrix(m)

def value_at(ras):                                 # intensity of the voxel at a RAS position
    i, j, k = [int(round(c)) for c in m.MultiplyPoint([ras[0], ras[1], ras[2], 1.0])[:3]]
    return arr[k, j, i]

v1 = value_at([10.0, 5.0, 0.0])
start = np.array([-25.0, 0.0, 0.0])
end = np.array([25.0, 0.0, 0.0])
line_max = max(value_at(start + (end - start) * t) for t in np.linspace(0.0, 1.0, 200))   # highest value along a line

values, counts = np.unique(arr, return_counts=True)            # each distinct value and its voxel count
percent = 100.0 * ((arr >= 300) & (arr <= 800)).sum() / arr.size   # percentage of voxels in a range
mean_above = arr[arr > 0].mean()                               # mean of the voxels above a threshold

mi = vtk.vtkMatrix4x4()
vol.GetIJKToRASMatrix(mi)
k, j, i = np.indices(arr.shape)
ras = np.stack([i, j, k, np.ones_like(i)], -1) @ slicer.util.arrayFromVTKMatrix(mi).T
d = np.abs(ras[..., :3] - np.array([0.0, 0.0, 0.0]))           # box or ROI: center here ...
box_mean = arr[(d[..., 0] <= 10.0) & (d[..., 1] <= 10.0) & (d[..., 2] <= 5.0)].mean()   # ... and half of each size here

with open(r'C:\data\out\result.txt', 'w') as f:
    f.write(str(v1) + '\n')
print('DONE', v1, line_max, percent, mean_above, box_mean, dict(zip(values.tolist(), counts.tolist())))
```

Write to the file exactly the numbers that were asked for, one per line with `f.write(str(x) + '\n')`.

**How many voxels have each value** (value counts): send this script 2 instead; every line of the file has the value AND its count:

```python
import numpy as np
arr = slicer.util.arrayFromVolume(slicer.util.getNode('MyVolume'))
values, counts = np.unique(arr, return_counts=True)
with open(r'C:\data\out\result.txt', 'w') as f:
    for v, c in zip(values.tolist(), counts.tolist()):
        f.write(str(v) + ' ' + str(c) + '\n')
print('DONE', dict(zip(values.tolist(), counts.tolist())))
```
 When `DONE` is printed and the file is written, reply with the numbers.

An ROI of size (20, 20, 10) has half sizes (10, 10, 5). These do NOT exist: `vol.GetVoxelValue`, `slicer.util.getVoxelValue`, `vol.GetScalarAt`, `arr[ras]`.
