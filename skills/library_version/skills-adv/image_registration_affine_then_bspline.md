---
description: Use when the user wants two images registered in two separate steps: first an affine step alone, then a BSpline registration that starts from the transform of the first step and stores its result in a second transform, with the final registered image on the grid of the fixed image in a new volume
category: transform
sources: 263
---
Load the two images in a first script of its own (`slicer.util.loadVolume(path)`, `SetName`, print `LOADED`). Then send this script once, as it is; change only the five names. It takes about fifteen seconds.

```python
# script 2: send after the LOADED line
fixed = slicer.util.getNode('MyFixed')
moving = slicer.util.getNode('MyMoving')
first = slicer.mrmlScene.AddNewNodeByClass('vtkMRMLLinearTransformNode', 'MyFirstStep')
bspline = slicer.mrmlScene.AddNewNodeByClass('vtkMRMLBSplineTransformNode', 'MyBSpline')
out = slicer.mrmlScene.AddNewNodeByClass('vtkMRMLScalarVolumeNode', 'MyRegistered')

# step 1: affine alone
p = {}
p['fixedVolume'] = fixed.GetID()
p['movingVolume'] = moving.GetID()
p['linearTransform'] = first.GetID()
p['useAffine'] = True
p['initializeTransformMode'] = 'useGeometryAlign'
p['samplingPercentage'] = 0.2
cli = slicer.cli.runSync(slicer.modules.brainsfit, None, p)
print('STEP 1', cli.GetStatusString(), cli.GetErrorText()[-300:])
slicer.mrmlScene.RemoveNode(cli)

# step 2: BSpline registration that starts from the transform of step 1
p = {}
p['fixedVolume'] = fixed.GetID()
p['movingVolume'] = moving.GetID()
p['initialTransform'] = first.GetID()
p['bsplineTransform'] = bspline.GetID()
p['outputVolume'] = out.GetID()
p['useBSpline'] = True
p['splineGridSize'] = '6,6,5'
p['samplingPercentage'] = 0.2
cli = slicer.cli.runSync(slicer.modules.brainsfit, None, p)
print('STEP 2', cli.GetStatusString(), cli.GetErrorText()[-300:])
slicer.mrmlScene.RemoveNode(cli)
print('DONE', first.GetName(), bspline.GetName(), bspline.GetClassName(), out.GetName(), out.GetImageData().GetDimensions())
```

`STEP 1 Completed`, `STEP 2 Completed` and `DONE` mean both registrations are finished and the registered image exists: reply; never run the script twice. Nothing is hardened.

These do NOT exist: `vtkMRMLBSplineTransform`, `slicer.modules.brainsfit.logic().Register`, `slicer.modules.elastix` (not installed), `slicer.util.registerVolumes`.
