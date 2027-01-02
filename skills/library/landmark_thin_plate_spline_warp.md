---
description: Use when the user wants a thin-plate spline (TPS) transform, a warp or a deformable (non-rigid) transform computed from two landmark (fiducial, point) lists so that every moving landmark lands exactly on its fixed landmark, also a model or other node warped with that thin-plate spline and hardened so that its points are really moved
category: transform
sources: 126, 254
---
Corresponding points are in the same order in both lists. Load both lists (and a model to warp, `slicer.util.loadModel(path)`) in a first script of its own (`slicer.util.loadMarkups(path)`, `SetName`, print `LOADED`), then send this script once, as it is:

```python
# script 2: send after the LOADED line
import vtk
fixed = slicer.util.getNode('MyFixedPoints')
moving = slicer.util.getNode('MyMovingPoints')
warp_node_name = None              # 'MyModel' = name of a model (or volume, segmentation) that is warped with the transform, otherwise None
harden = False                     # True = harden the warp on that node, so that its own points are really moved
src = vtk.vtkPoints()
dst = vtk.vtkPoints()
for i in range(moving.GetNumberOfControlPoints()):
    src.InsertNextPoint(moving.GetNthControlPointPosition(i))
    dst.InsertNextPoint(fixed.GetNthControlPointPosition(i))
tps = vtk.vtkThinPlateSplineTransform()
tps.SetSourceLandmarks(src)        # from the moving points ...
tps.SetTargetLandmarks(dst)        # ... onto the fixed points
tps.SetBasisToR()
tps.Update()
t = slicer.mrmlScene.AddNewNodeByClass('vtkMRMLTransformNode', 'MyWarp')
t.SetAndObserveTransformToParent(tps)
moving.SetAndObserveTransformNodeID(t.GetID())     # only if the moving points must be moved with it
if warp_node_name:
    node = slicer.util.getNode(warp_node_name)
    node.SetAndObserveTransformNodeID(t.GetID())
    if harden:
        node.HardenTransform()
    print('WARPED', node.GetName(), 'hardened', node.GetParentTransformNode() is None)
print('DONE', t.GetName(), t.GetClassName(), 'landmarks', src.GetNumberOfPoints())
```

When `DONE` is printed the transform exists: reply; never run the script twice.

These do NOT exist: `vtkMRMLThinPlateSplineTransformNode`, `t.SetMatrixTransformToParent(tps)`, `slicer.util.thinPlateSpline`, `moving.GetControlPoints()`.
