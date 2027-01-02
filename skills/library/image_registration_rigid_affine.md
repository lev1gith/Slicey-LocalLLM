---
description: Use when the user wants two images (volumes, scans) registered or aligned automatically by their intensities with a rigid or affine image registration (rigid stage followed by an affine stage; General Registration, BRAINS, BRAINSFit), the result stored in a linear transform and applied to the moving image, also when the images are far apart, a resampled registered output volume is wanted, or the shift found by the registration must be reported
category: transform
sources: 127, 128, 129, 130, 131, 141, 259
---
The first image is the fixed one; the image to be aligned is the moving one. Use these two scripts as they are; change only paths, names and the settings marked with a comment.

```python
# script 1: only load
fixed = slicer.util.loadVolume(r'C:\data\fixed.nrrd')
fixed.SetName('MyFixed')
moving = slicer.util.loadVolume(r'C:\data\moving.nrrd')
moving.SetName('MyMoving')
print('LOADED', fixed.GetName(), moving.GetName())
```

```python
# script 2: send after the LOADED line; it takes a few seconds
fixed = slicer.util.getNode('MyFixed')
moving = slicer.util.getNode('MyMoving')
t = slicer.mrmlScene.AddNewNodeByClass('vtkMRMLLinearTransformNode', 'MyRegistration')
p = {}
p['fixedVolume'] = fixed.GetID()
p['movingVolume'] = moving.GetID()
p['linearTransform'] = t.GetID()
p['useRigid'] = True
p['useAffine'] = False                               # True only if an affine registration is asked for (useRigid stays True)
p['initializeTransformMode'] = 'useGeometryAlign'    # also right when the images are far apart
p['samplingPercentage'] = 0.2
registered_name = None                               # name such as 'MyRegistered' if a registered / resampled image volume is asked for, otherwise None
if registered_name:
    out = slicer.mrmlScene.AddNewNodeByClass('vtkMRMLScalarVolumeNode', registered_name)
    p['outputVolume'] = out.GetID()                  # the moving image resampled on the grid of the fixed image
cli = slicer.cli.runSync(slicer.modules.brainsfit, None, p)
print('STATUS', cli.GetStatusString(), cli.GetErrorText()[-300:])
slicer.mrmlScene.RemoveNode(cli)
moving.SetAndObserveTransformNodeID(t.GetID())       # the moving image is now under the transform: aligned
M = slicer.util.arrayFromTransformMatrix(t)
distance = float((M[:3, 3] ** 2).sum() ** 0.5)
distance_path = None                                 # r'C:\data\out\shift.txt' if the shift distance must be written to a file, otherwise None
if distance_path:
    with open(distance_path, 'w') as f:
        f.write(str(distance))
print('DONE', t.GetName(), 'translation', M[:3, 3], 'shift distance mm', distance)
```

`STATUS Completed` and then `DONE` mean the registration is finished and applied: reply with the printed values and do not run it again. Do not call `HardenTransform()`: the moving image must stay under the transform. A registered image is saved with `slicer.util.saveNode(out, path)` in a next script. The fixed image is never put under a transform.

These do NOT exist: `slicer.modules.brainsfit.logic().Register`, `slicer.util.registerVolumes`, `slicer.modules.generalregistration`, `import BRAINSFit`, `slicer.mrmlScene.getNode`.
