---
description: Use when the user wants a BSpline (deformable, nonlinear, warp) transform converted to a grid transform sampled on the voxel grid of a volume, or the inverse of a deformable (BSpline, grid, thin-plate spline) transform as a second new transform node while the loaded transform stays as it is
category: transform
sources: 270, 290
---
Script 1 only loads: the transform file with `warp = slicer.util.loadTransform(path)` (a BSpline file gives a `vtkMRMLBSplineTransformNode`) and, for a grid transform, the volume with `slicer.util.loadVolume(path)` and `SetName`; it prints `LOADED`. Then send ONE of these scripts once.

**Convert to a grid transform** (sampled on the voxel grid of a volume):

```python
# script 2: send after the LOADED line
vol = slicer.util.getNode('MyVolume')
grid = slicer.modules.transforms.logic().ConvertToGridTransform(warp, vol)     # new transform node holding a grid; warp itself is not changed
grid.SetName('MyGrid')
print('DONE', grid.GetName(), grid.GetClassName(), 'from', warp.GetName(), warp.GetClassName())
```

**Inverse of a deformable transform** as a new node:

```python
# script 2: send after the LOADED line
inverse = slicer.mrmlScene.AddNewNodeByClass('vtkMRMLTransformNode', 'MyInverse')
inverse.SetAndObserveTransformFromParent(warp.GetTransformToParent())     # the same warp, used in the opposite direction
print('DONE', inverse.GetName(), 'is the inverse of', warp.GetName(), 'linear', inverse.IsLinear())
```

When `DONE` is printed the new transform exists and the task is finished: reply; never run the script twice and never load the file a second time. A deformable transform has no matrix: `np.linalg.inv`, `slicer.util.arrayFromTransformMatrix` and `GetMatrixTransformToParent` only work for linear transforms. Do not call `warp.Inverse()`: that would change the loaded transform itself.

These do NOT exist: `slicer.util.convertToGridTransform`, `warp.ConvertToGrid`, `warp.GetInverse()`, `slicer.modules.transforms.logic().InvertTransform`.
