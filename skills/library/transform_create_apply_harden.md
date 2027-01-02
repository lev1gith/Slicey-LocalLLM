---
description: Use when the user wants a linear transform created to move, shift, translate, turn or rotate (around the origin) a volume, model, point list or other node, wants one transform applied to several nodes, or wants a transform hardened so that the move is permanent
category: transform
sources: 67, 68, 73, 279
---
A transform is its own node, `vtkMRMLLinearTransformNode`. Build the motion with `vtk.vtkTransform()`, copy its matrix into the node, then put each data node under it with `node.SetAndObserveTransformNodeID(t.GetID())`. That applies the transform without hardening: the node stays under it and can still be adjusted. `node.HardenTransform()` bakes it into the node; only call it when the user asks to harden.

RAS axes: R is x, A is y, S is z. Moving 5 mm anterior is `Translate(0, 5, 0)`. Rotating around the superior-inferior axis is `RotateZ(degrees)`; left-right is `RotateX`, anterior-posterior is `RotateY`.

These do NOT exist: `slicer.modules.transforms.AddNewTransformNode`, `node.ApplyTransform(transformNode)`, `slicer.modules.segmentations.logic().ApplyTransform`, `node.GetTransform()`, `transformNode.SetTranslation`, `transformNode.SetMatrix`, `slicer.util.createTransform`.

```python
# script 2: send after the LOADED line of the loading script
import vtk
move_names = ['MyVolume', 'MyModel']    # every node that should move: volume, model, point list, segmentation
harden = False                          # True only if the user asks to harden (permanent: the node's own coordinates change)
t = slicer.mrmlScene.AddNewNodeByClass('vtkMRMLLinearTransformNode', 'MyTransform')
print('CREATED', t.GetName(), t.GetID())
motion = vtk.vtkTransform()
motion.Translate(1.0, 2.0, 3.0)        # or motion.RotateZ(30.0)
t.SetMatrixTransformToParent(motion.GetMatrix())
for name in move_names:
    node = slicer.util.getNode(name)
    node.SetAndObserveTransformNodeID(t.GetID())
    if harden:
        node.HardenTransform()
    parent = node.GetParentTransformNode()
    print('DONE', name, 'under', parent.GetName() if parent else 'no transform (hardened)')
```

When a `DONE` line is printed for every node, the task is finished: reply. Keep the print lines as they are: `node.GetTransform()` and `vtkTransform.GetTranslation()` do NOT exist. A transform file is loaded with `t = slicer.util.loadTransform(path)` in script 1 (then leave out the `AddNewNodeByClass`, `motion` and `SetMatrixTransformToParent` lines) and saved with `slicer.util.saveNode(t, path)`. Never call `SetAndObserveTransformNodeID` or `HardenTransform` a second time on a node that is already hardened: it would be moved twice. Do not create the transform again; after an error get it with `slicer.util.getNode('MyTransform')`. To save a moved node afterwards, use `slicer.util.saveNode(node, path)` in a next script.
