---
description: Use when the user wants a model or other node scaled (made larger, twice as large, smaller) about its center so that the center stays where it is, mirrored (reflected, flipped left-right, mirror image) across a plane such as the sagittal plane R = 0 or a shifted plane R = 10, a mirrored copy of a model, or rotated about an axis with any direction (diagonal axis) or about a pivot point that stays in place, with a linear transform that is hardened or not
category: transform
sources: 281, 282, 283, 286, 287
---
Load the model or point list in a first script of its own (`SetName`, print `LOADED`). Then send this script once; change only the names and the settings at the top.

```python
# script 2: send after the LOADED line
import vtk
node = slicer.util.getNode('MyModel')        # the node to transform; node = None if only the transform is asked for
transform_name = 'MyTransform'
kind = 'scale'                               # 'scale', 'mirror' or 'rotate'
scale = (2.0, 2.0, 2.0)                      # kind 'scale': factors along R, A, S; twice as large = (2.0, 2.0, 2.0)
mirror = (-1.0, 1.0, 1.0)                    # kind 'mirror': left-right, across a sagittal plane (-1, 1, 1); front-back, coronal plane (1, -1, 1); up-down, axial plane (1, 1, -1)
rotate_deg = 45.0                            # kind 'rotate': angle in degrees
rotate_axis = (0.0, 1.0, 0.0)                # direction of the axis: R (1, 0, 0), A (0, 1, 0), S (0, 0, 1), diagonal (1, 1, 1)
fixed_point = 'CHOOSE'                       # replace CHOOSE with the point that stays in place: (0.0, 0.0, 0.0) for the origin or a mirror plane R = 0, A = 0 or S = 0; a point on the mirror plane such as (10.0, 0.0, 0.0) for the plane R = 10; the pivot point such as (10.0, 20.0, 30.0); or 'center' = the center of the node (about its own center, in place)
harden = False                               # True = permanent: the node's own points are changed
copy_name = None                             # 'MyMirrored' = leave the model unchanged and make a transformed copy with this name (models only)

c = fixed_point
if fixed_point == 'center':
    b = [0.0] * 6
    node.GetRASBounds(b)
    c = ((b[0] + b[1]) / 2, (b[2] + b[3]) / 2, (b[4] + b[5]) / 2)
v = vtk.vtkTransform()
v.Translate(c[0], c[1], c[2])
if kind == 'scale':
    v.Scale(scale[0], scale[1], scale[2])
if kind == 'mirror':
    v.Scale(mirror[0], mirror[1], mirror[2])
if kind == 'rotate':
    v.RotateWXYZ(rotate_deg, rotate_axis[0], rotate_axis[1], rotate_axis[2])
v.Translate(-c[0], -c[1], -c[2])
t = slicer.mrmlScene.AddNewNodeByClass('vtkMRMLLinearTransformNode', transform_name)
t.SetMatrixTransformToParent(v.GetMatrix())
target = node
if copy_name:
    surface = vtk.vtkPolyData()
    surface.DeepCopy(node.GetPolyData())
    target = slicer.modules.models.logic().AddModel(surface)
    target.SetName(copy_name)
    harden = True
if target:
    target.SetAndObserveTransformNodeID(t.GetID())
    if harden:
        target.HardenTransform()
    b = [0.0] * 6
    target.GetRASBounds(b)
    print('BOUNDS', target.GetName(), [round(x, 2) for x in b], 'hardened', target.GetParentTransformNode() is None)
print('DONE', t.GetName(), kind, 'fixed point', c, slicer.util.arrayFromTransformMatrix(t).round(3).tolist())
```

When `DONE` is printed the task is finished: reply; never run the script twice. After hardening the node is no longer under the transform; that is correct. Without hardening the node stays under the transform and its own points are unchanged.

These do NOT exist: `node.Scale`, `node.SetScale`, `t.SetMatrix`, `t.Scale`, `slicer.util.mirrorModel`, `vtk.vtkTransform().Mirror`, `vtkTransform().RotateS`, `node.Clone()`.
