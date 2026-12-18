---
description: Use when the user wants a translation, rotation or scaling applied to a volume, model, markup or segmentation through a linear transform, with or without hardening
category: transform
sources: esc-0005
---
Create the transform with `slicer.mrmlScene.AddNewNodeByClass('vtkMRMLLinearTransformNode', name)`. Build a `vtk.vtkMatrix4x4()`, which starts as identity, and set it with `t.SetMatrixTransformToParent(m)`. Attach the transform to a node with `node.SetAndObserveTransformNodeID(t.GetID())`. This moves the node in the views but does not change its data. Call `node.HardenTransform()` only if the user asks to harden or bake in the transform.

Slicer uses RAS coordinates in millimeters. The translation is column 3 of the matrix: row 0 is R/L, row 1 is A/P, row 2 is S/I. Positive values move toward R, A or S. Negative values move toward L, P or I. For rotation or scaling, make a `vtk.vtkTransform()`, call `RotateX`, `RotateY`, `RotateZ` (in degrees), `Scale(...)` or `Translate(...)`, and pass `tr.GetMatrix()` to `SetMatrixTransformToParent`.

These do NOT exist: `transformNode.SetMatrix`, `SetTranslation`, `SetTransformComponent`, `slicer.transforms`, `slicer.util.setTransformMatrix`. Use `vtkMRMLLinearTransformNode`, not the plain `vtkMRMLTransformNode`.

Load the data and apply the transform in one script. If a script fails partway, fetch nodes that already exist with `slicer.util.getNode(name)` instead of loading or creating them again. This avoids duplicate nodes.

```python
import vtk
vol = slicer.util.loadVolume(path)
vol.SetName('MyVolume')
t = slicer.mrmlScene.AddNewNodeByClass('vtkMRMLLinearTransformNode', 'MyTransform')
m = vtk.vtkMatrix4x4()
m.SetElement(0, 3, 5.0)   # 5 mm toward R
# rotation instead: tr = vtk.vtkTransform(); tr.RotateZ(45); m = tr.GetMatrix()
t.SetMatrixTransformToParent(m)
vol.SetAndObserveTransformNodeID(t.GetID())
chk = vtk.vtkMatrix4x4()
t.GetMatrixTransformToParent(chk)
print(vol.GetName(), vol.GetTransformNodeID(), t.GetID(), t.GetName(), [chk.GetElement(i, 3) for i in range(3)])
print([n.GetName() for n in slicer.util.getNodesByClass('vtkMRMLLinearTransformNode')])
```

Before replying, confirm that the node's transform ID equals the transform's ID. Confirm that the printed translation is on the intended axis with the intended sign. Make sure only one transform has the requested name.
