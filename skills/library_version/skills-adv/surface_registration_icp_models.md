---
description: Use when the user wants two models (surfaces, meshes, shapes) registered: a surface registration with iterative closest point (ICP) that moves the source model onto the target model, rigid or with a uniform scale factor (similarity) or affine, stored in a linear transform, with the source model put under it
category: transform
sources: 292, 293
---
Load both models in a first script of its own (`slicer.util.loadModel(path)`, `SetName`, print `LOADED`). Then send this script once; change only the names and `mode`.

```python
# script 2: send after the LOADED line
import vtk
target = slicer.util.getNode('MyTargetModel')      # stays where it is
source = slicer.util.getNode('MySourceModel')      # is moved onto the target
transform_name = 'MyICPTransform'
mode = 'rigid'                                     # 'rigid' = rotation and translation; 'similarity' = also one uniform scale factor; 'affine'
harden = False                                     # True only if the user asks to harden

icp = vtk.vtkIterativeClosestPointTransform()
icp.SetSource(source.GetPolyData())
icp.SetTarget(target.GetPolyData())
if mode == 'rigid':
    icp.GetLandmarkTransform().SetModeToRigidBody()
if mode == 'similarity':
    icp.GetLandmarkTransform().SetModeToSimilarity()
if mode == 'affine':
    icp.GetLandmarkTransform().SetModeToAffine()
icp.SetMaximumNumberOfIterations(300)
icp.SetMaximumNumberOfLandmarks(3000)
icp.StartByMatchingCentroidsOn()
icp.CheckMeanDistanceOn()
icp.SetMaximumMeanDistance(0.0001)
icp.Update()
t = slicer.mrmlScene.AddNewNodeByClass('vtkMRMLLinearTransformNode', transform_name)
t.SetMatrixTransformToParent(icp.GetMatrix())
source.SetAndObserveTransformNodeID(t.GetID())     # the source model now lies on the target
if harden:
    source.HardenTransform()
M = slicer.util.arrayFromTransformMatrix(t)
print('DONE', t.GetName(), mode, 'iterations', icp.GetNumberOfIterations(), 'mean distance', icp.GetMeanDistance(), 'matrix', M.round(3).tolist())
```

When `DONE` is printed the registration is finished and applied: reply; never run the script twice. The target model is never put under a transform. The models have different points, so a landmark registration of their points is not possible; ICP is the method.

These do NOT exist: `slicer.modules.surfaceregistration`, `slicer.util.registerModels`, `vtk.vtkICPTransform`, `icp.SetModeToRigidBody` (the mode is set on `icp.GetLandmarkTransform()`), `slicer.modules.models.logic().RegisterModels`.
