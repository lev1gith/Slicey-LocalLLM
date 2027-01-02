---
description: Use when the user wants the centers of two images (volumes) aligned without running a registration: a linear transform that only translates by the vector from the center of the moving image to the center of the fixed image, with the moving image put under it so that the two image centers coincide
category: transform
sources: 295
---
Load both volumes in a first script of its own (`slicer.util.loadVolume(path)`, `SetName`, print `LOADED`). Then send this script once; change only the names.

```python
# script 2: send after the LOADED line
import vtk
fixed = slicer.util.getNode('MyFixed')
moving = slicer.util.getNode('MyMoving')
transform_name = 'MyCenterAlign'

def center(vol):                       # center of the image in RAS
    b = [0.0] * 6
    vol.GetRASBounds(b)
    return [(b[0] + b[1]) / 2, (b[2] + b[3]) / 2, (b[4] + b[5]) / 2]

cf = center(fixed)
cm = center(moving)                    # measured before the moving image is put under the transform
shift = [cf[0] - cm[0], cf[1] - cm[1], cf[2] - cm[2]]      # from the center of moving to the center of fixed
v = vtk.vtkTransform()
v.Translate(shift[0], shift[1], shift[2])
t = slicer.mrmlScene.AddNewNodeByClass('vtkMRMLLinearTransformNode', transform_name)
t.SetMatrixTransformToParent(v.GetMatrix())
moving.SetAndObserveTransformNodeID(t.GetID())             # not hardened
print('DONE', t.GetName(), 'translation R A S', shift, 'center of moving now', center(moving), 'center of fixed', cf)
```

When `DONE` shows the same two centers the task is finished: reply; never run the script twice. No registration module is used and the fixed image is not put under a transform.

These do NOT exist: `vol.GetCenter()`, `slicer.util.centerOfVolume`, `t.SetTranslation`, `t.SetMatrix`, `slicer.modules.volumes.logic().AlignCenters`.
