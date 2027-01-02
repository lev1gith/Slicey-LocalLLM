---
description: Use when the user wants an object in an image stood upright: the centroid and the axes of the bright object (voxels above a value), and a linear transform named by the user that rotates the image about the centroid of the object so that its long axis points along the S axis (or another axis) while the centroid stays in place, applied to the image without hardening
category: transform
sources: 294
---
Load the volume in a first script of its own (`slicer.util.loadVolume(path)`, `SetName`, print `LOADED`). Then send this script once; change only the names and the settings at the top.

```python
# script 2: send after the LOADED line
import vtk, numpy as np
vol = slicer.util.getNode('MyVolume')
transform_name = 'MyUpright'
threshold = 250.0                      # the object is every voxel above this value
target_axis = (0.0, 0.0, 1.0)          # where the longest axis must point: S (0, 0, 1), A (0, 1, 0), R (1, 0, 0)
harden = False                         # True only if the user asks to harden

a = slicer.util.arrayFromVolume(vol)
kji = np.argwhere(a > threshold)                           # voxel indexes k, j, i of the object
m = vtk.vtkMatrix4x4()
vol.GetIJKToRASMatrix(m)
ijk_to_ras = slicer.util.arrayFromVTKMatrix(m)
X = kji[:, ::-1] @ ijk_to_ras[:3, :3].T + ijk_to_ras[:3, 3]     # RAS position of every object voxel
centroid = X.mean(axis=0)
values, vectors = np.linalg.eigh(np.cov((X - centroid).T))  # principal axes; the last column belongs to the largest value
long_axis = vectors[:, -1]
z = np.array(target_axis, dtype=float)
if float(long_axis @ z) < 0:
    long_axis = -long_axis
angle = float(np.degrees(np.arccos(np.clip(long_axis @ z, -1, 1))))
turn_axis = np.cross(long_axis, z)                         # rotating about this axis brings the long axis onto the target axis
v = vtk.vtkTransform()
v.Translate(centroid[0], centroid[1], centroid[2])
if angle > 0.01:
    v.RotateWXYZ(angle, turn_axis[0], turn_axis[1], turn_axis[2])
v.Translate(-centroid[0], -centroid[1], -centroid[2])
t = slicer.mrmlScene.AddNewNodeByClass('vtkMRMLLinearTransformNode', transform_name)
t.SetMatrixTransformToParent(v.GetMatrix())
vol.SetAndObserveTransformNodeID(t.GetID())                # applied to the image, not hardened
if harden:
    vol.HardenTransform()
print('DONE', t.GetName(), 'centroid', centroid.round(2).tolist(), 'long axis', long_axis.round(3).tolist(), 'rotated by deg', round(angle, 2), 'voxels', len(X))
```

When `DONE` is printed the transform exists and is applied: reply with the printed centroid and axis; never run the script twice and never load the file again.

These do NOT exist: `slicer.util.principalAxes`, `vol.GetCentroid()`, `np.linalg.pca`, `vtkTransform().RotateS`, `t.SetMatrix`.
