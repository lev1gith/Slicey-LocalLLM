---
description: Use when the user wants two landmark (fiducial, point) lists registered or aligned (six points marked in two scans): a rigid, similarity (with uniform scaling) or affine linear transform that moves the moving landmarks onto the fixed landmarks, the registration error (RMS distance), the scale factor or the rotation angle of that transform, or another node moved with that landmark transform
category: transform
sources: 122, 123, 124, 125, 139, 146, 247, 252, 253, 255, 256
---
Corresponding points must be in the same order in both lists. Load both lists (and anything else) in a first script of its own, then send this script once. The transform moves the **moving** points onto the **fixed** points.

```python
# script 2: send after the LOADED line
import vtk, numpy as np
fixed = slicer.util.getNode('MyFixedPoints')
moving = slicer.util.getNode('MyMovingPoints')
also_move = None                   # None, or the name of another loaded node (image, model) to move with the same transform
harden = False                     # True if that move must be permanent (hardened)
save_moved_path = None             # None, or the file path to save the moved node to
number_path, number = None, 'rms'  # None, or a file path to write one number to: 'rms' (registration error), 'scale' or 'angle'
src = vtk.vtkPoints()
dst = vtk.vtkPoints()
for i in range(moving.GetNumberOfControlPoints()):
    src.InsertNextPoint(moving.GetNthControlPointPosition(i))
    dst.InsertNextPoint(fixed.GetNthControlPointPosition(i))
lt = vtk.vtkLandmarkTransform()
lt.SetSourceLandmarks(src)
lt.SetTargetLandmarks(dst)
lt.SetModeToRigidBody()            # rigid (rotation + translation). With uniform scaling (similarity): lt.SetModeToSimilarity()   affine: lt.SetModeToAffine()
lt.Update()
t = slicer.mrmlScene.AddNewNodeByClass('vtkMRMLLinearTransformNode', 'MyLandmarkTransform')
t.SetMatrixTransformToParent(lt.GetMatrix())
M = slicer.util.arrayFromVTKMatrix(lt.GetMatrix())
P = np.array([moving.GetNthControlPointPosition(i) for i in range(moving.GetNumberOfControlPoints())])
F = np.array([fixed.GetNthControlPointPosition(i) for i in range(fixed.GetNumberOfControlPoints())])
rms = float(np.sqrt((((P @ M[:3, :3].T + M[:3, 3]) - F) ** 2).sum(axis=1).mean()))
scale = float(abs(np.linalg.det(M[:3, :3])) ** (1.0 / 3.0))
angle = float(np.degrees(np.arccos(np.clip((np.trace(M[:3, :3]) / scale - 1) / 2, -1, 1))))
moving.SetAndObserveTransformNodeID(t.GetID())      # the moving points now lie on the fixed ones
if also_move:
    node = slicer.util.getNode(also_move)
    node.SetAndObserveTransformNodeID(t.GetID())
    if harden:
        node.HardenTransform()
    if save_moved_path:
        print('SAVED', slicer.util.saveNode(node, save_moved_path))
if number_path:
    with open(number_path, 'w') as f:
        f.write(str({'rms': rms, 'scale': scale, 'angle': angle}[number]))
print('DONE', t.GetName(), 'RMS distance after registration mm', rms, 'scale factor', scale, 'rotation angle deg', angle,
      '; hardened nodes have no parent transform any more, that is correct; nothing is left to verify' if harden else '')
```

To save the transform itself add `slicer.util.saveNode(t, path)` before the `print`.

When `DONE` is printed the task is finished, including moving, hardening and saving: reply; never run the script twice (a hardened node would move twice). Never compute the transform, scale or angle with your own numpy code (SVD, centroids): `vtkLandmarkTransform` does it.

These do NOT exist: `slicer.modules.fiducialregistration.logic().Register`, `slicer.util.registerLandmarks`, `vtk.vtkLandmarkTransform().SetModeToRigid()`, `moving.GetControlPoints()`, `t.SetMatrix`.
