---
description: Use when the user wants to convert between a voxel index (i, j, k) and RAS of an image: the RAS position of the center of the voxel with a given index (i, j, k), the index (i, j, k) of the voxel that contains a RAS position and its value, or the linearly interpolated (trilinear) intensity of the image between voxels
category: measure
sources: 387, 395
---
Load the volume in a first script of its own (`vol = slicer.util.loadVolume(path)`, `vol.SetName('MyVolume')`, print `LOADED`). Then send this script once; change only the name, the index, the position, `wanted` and the file path.

```python
# script 2: send after the LOADED line
import vtk, numpy as np
from scipy.ndimage import map_coordinates
vol = slicer.util.getNode('MyVolume')
arr = slicer.util.arrayFromVolume(vol)                 # indexed [k, j, i]
ijk_to_ras = vtk.vtkMatrix4x4()            # index -> position
vol.GetIJKToRASMatrix(ijk_to_ras)
ras_to_ijk = vtk.vtkMatrix4x4()            # position -> index (needed for a value or interpolation at a RAS position)
vol.GetRASToIJKMatrix(ras_to_ijk)

index = [10, 20, 5]                                    # a voxel index (i, j, k)
ras_of_index = list(ijk_to_ras.MultiplyPoint([index[0], index[1], index[2], 1.0])[:3])        # RAS position of the center of that voxel

position = [-20.5, -16.0, 30.0]                        # a position, RAS
f = ras_to_ijk.MultiplyPoint([position[0], position[1], position[2], 1.0])[:3]                # index with fractions (i, j, k)
i, j, k = [int(round(c)) for c in f]                   # the voxel at that position
value = float(arr[k, j, i])                            # its value
interpolated = float(map_coordinates(arr.astype(float), [[f[2]], [f[1]], [f[0]]], order=1)[0])     # linear (trilinear) interpolation

results = {'ras_of_index': ras_of_index, 'index_at_position': [i, j, k], 'value_at_position': [value], 'interpolated_at_position': [interpolated]}
wanted = ['ras_of_index', 'index_at_position', 'value_at_position']      # what the user asked for, in the order asked: one line each
with open(r'C:\data\out\result.txt', 'w') as f:
    for w in wanted:
        f.write(' '.join(str(x) for x in results[w]) + '\n')
print('DONE', [(w, results[w]) for w in wanted])
```

For ONLY the linearly interpolated (trilinear) intensity at a RAS position, send this shorter complete script instead (every line is needed: without `ras_to_ijk` the result is wrong):

```python
import vtk
from scipy.ndimage import map_coordinates
vol = slicer.util.getNode('MyVolume')
position = [-20.5, -16.0, 30.0]                        # RAS
ras_to_ijk = vtk.vtkMatrix4x4()
vol.GetRASToIJKMatrix(ras_to_ijk)
i, j, k = ras_to_ijk.MultiplyPoint([position[0], position[1], position[2], 1.0])[:3]     # voxel index with fractions
interpolated = float(map_coordinates(slicer.util.arrayFromVolume(vol).astype(float), [[k], [j], [i]], order=1)[0])
with open(r'C:\data\out\result.txt', 'w') as out:
    out.write(str(interpolated))
print('DONE interpolated', interpolated, 'at index', (i, j, k))
```

When `DONE` is printed the file is written: reply with the printed values and do not run it again.

Notes: the numpy array is indexed `arr[k, j, i]`, the reverse of (i, j, k). These do NOT exist: `vol.GetVoxelValue`, `vol.IJKToRAS`, `vol.GetRASFromIJK`, `slicer.util.ijkToRas`, `vol.GetInterpolatedValue`, `arr[ras]`.
