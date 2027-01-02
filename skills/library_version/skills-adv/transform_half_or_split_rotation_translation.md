---
description: Use when the user wants half of a transform (half way, half of that motion: half the rotation angle, so that applying it twice gives the same result as the full transform once), or a rigid transform split (decomposed, separated) into two linear transforms, a rotation part that only rotates and a translation part that only translates, with the rotation part put under the translation part
category: transform
sources: 289, 291
---
Send ONE script. The full transform is either loaded in a script before it (`full = slicer.util.loadTransform(path)`, print `LOADED`) or created here with `motion`. Keep the functions, the one `full = ...` line that fits, and only the block that was asked for.

```python
import vtk, numpy as np

def make(name, M):                                   # new linear transform node with the numpy matrix M
    t = slicer.mrmlScene.AddNewNodeByClass('vtkMRMLLinearTransformNode', name)
    slicer.util.updateTransformMatrixFromArray(t, np.array(M, dtype=float))
    return t

def motion(rotate_deg=0.0, axis=(0, 0, 1), translate=(0.0, 0.0, 0.0)):     # rotation about the axis first, then the translation; S axis (0, 0, 1), A (0, 1, 0), R (1, 0, 0)
    v = vtk.vtkTransform()
    v.Translate(translate[0], translate[1], translate[2])
    v.RotateWXYZ(rotate_deg, axis[0], axis[1], axis[2])
    return slicer.util.arrayFromVTKMatrix(v.GetMatrix())

full = make('MyFull', motion(rotate_deg=60.0, axis=(0, 0, 1), translate=(20.0, 0.0, 10.0)))   # only if the full transform is new; a loaded one is already in the variable full
M = slicer.util.arrayFromTransformMatrix(full)

# block A: half of the transform (applying it twice equals the full transform)
v = vtk.vtkTransform()
v.SetMatrix(slicer.util.vtkMatrixFromArray(M))
w = v.GetOrientationWXYZ()                           # angle in degrees and axis of the full rotation
h = vtk.vtkTransform()
h.RotateWXYZ(w[0] / 2.0, w[1], w[2], w[3])           # half the angle about the same axis
H = slicer.util.arrayFromVTKMatrix(h.GetMatrix())
H[:3, 3] = np.linalg.lstsq(np.eye(3) + H[:3, :3], M[:3, 3], rcond=None)[0]     # the translation that gives the full translation when applied twice
half = make('MyHalf', H)
print('DONE', half.GetName(), 'angle', w[0] / 2.0, H.round(3).tolist(), 'twice equals full:', bool(np.allclose(H @ H, M, atol=1e-6)))

# block B: split into a rotation part and a translation part; rotation part under the translation part
R = M.copy()
R[:3, 3] = 0.0                                       # rotation only
T = np.eye(4)
T[:3, 3] = M[:3, 3]                                  # translation only
rotation_part = make('MyRotationPart', R)
translation_part = make('MyTranslationPart', T)
rotation_part.SetAndObserveTransformNodeID(translation_part.GetID())     # a node under the rotation part is rotated first, then translated: the same as the full transform
print('DONE', rotation_part.GetName(), 'under', translation_part.GetName(), 'translation', M[:3, 3].tolist(), 'check:', bool(np.allclose(T @ R, M)))
```

When `DONE` is printed with `True` at the end the task is finished: reply; create each transform only once. Half of a transform is NOT half of the translation numbers: use block A as it is.

These do NOT exist: `t.SetMatrix`, `scipy` (not installed), `t.GetRotation()`, `t.SetParentTransformNode`, `np.linalg.sqrtm`, `slicer.util.arrayFromTransform`.
