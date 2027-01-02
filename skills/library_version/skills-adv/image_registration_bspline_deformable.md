---
description: Use when the user wants a deformable (non-rigid, BSpline, elastic, warping) image registration of two images, a distortion corrected by registration, the BSpline transform stored or saved to a file, or the warped registered image as a new volume (General Registration, BRAINS, BRAINSFit)
category: transform
sources: 132, 133, 261
---
The first image is the fixed one; the distorted image is the moving one. Use these two scripts as they are; change only paths and names.

```python
# script 1: only load
fixed = slicer.util.loadVolume(r'C:\data\fixed.nrrd')
fixed.SetName('MyFixed')
moving = slicer.util.loadVolume(r'C:\data\moving.nrrd')
moving.SetName('MyMoving')
print('LOADED', fixed.GetName(), moving.GetName())
```

```python
# script 2: send after the LOADED line; it takes about ten seconds
fixed = slicer.util.getNode('MyFixed')
moving = slicer.util.getNode('MyMoving')
t = slicer.mrmlScene.AddNewNodeByClass('vtkMRMLBSplineTransformNode', 'MyBSpline')
out = slicer.mrmlScene.AddNewNodeByClass('vtkMRMLScalarVolumeNode', 'MyWarped')
p = {}
p['fixedVolume'] = fixed.GetID()
p['movingVolume'] = moving.GetID()
p['bsplineTransform'] = t.GetID()
p['outputVolume'] = out.GetID()
p['useBSpline'] = True
p['splineGridSize'] = '6,6,5'
p['initializeTransformMode'] = 'useGeometryAlign'
p['samplingPercentage'] = 0.2
cli = slicer.cli.runSync(slicer.modules.brainsfit, None, p)
print('STATUS', cli.GetStatusString(), cli.GetErrorText()[-300:])
slicer.mrmlScene.RemoveNode(cli)
transform_path = None                # r'C:\data\out\deformable.h5' = save the BSpline transform to this file
image_path = None                    # r'C:\data\out\corrected.nrrd' = save the corrected image to this file
if transform_path:
    print('SAVED', slicer.util.saveNode(t, transform_path))
if image_path:
    print('SAVED', slicer.util.saveNode(out, image_path))
print('DONE', t.GetName(), t.GetClassName(), out.GetName(), out.GetImageData().GetDimensions())
```

`STATUS Completed` and then `DONE` mean the registration is finished: `MyBSpline` holds the deformable transform and `MyWarped` the corrected image. Reply, and do not run it again. A transform is saved only with `slicer.util.saveNode(t, path)`, never with `open()`.

There is no `p['linearTransform']` line and no `p['useRigid']` line in a BSpline registration. These do NOT exist: `vtkMRMLBSplineTransform`, `slicer.modules.brainsfit.logic().Register`, `slicer.modules.elastix` (not installed), `slicer.util.registerVolumes`.
