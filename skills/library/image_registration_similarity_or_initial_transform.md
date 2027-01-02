---
description: Use when the user wants an image registration (General Registration, BRAINS) with special settings: a similarity registration (rotation, translation and one uniform scale factor, uniformly magnified, no shearing or anisotropic scaling, 7 degrees of freedom, ScaleVersor3D), a registration that needs a starting point and uses an initial transform loaded from a file (rough manual alignment), a model (marker) that belongs to the moving image put under the result together with it without hardening, or the rotation angle in degrees of the resulting transform written to a file
category: transform
sources: 257, 258, 262, 265
---
The first image is the fixed one; the image to be aligned is the moving one. Use these two scripts as they are; change only paths, names and the settings marked with a comment. A transform file for the start is loaded in script 1 too (`start = slicer.util.loadTransform(path)`, `start.SetName('MyStart')`), like a model that belongs to the moving image (`slicer.util.loadModel(path)`, `SetName`).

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
import numpy as np
fixed = slicer.util.getNode('MyFixed')
moving = slicer.util.getNode('MyMoving')
t = slicer.mrmlScene.AddNewNodeByClass('vtkMRMLLinearTransformNode', 'MyRegistration')
p = {}
p['fixedVolume'] = fixed.GetID()
p['movingVolume'] = moving.GetID()
p['linearTransform'] = t.GetID()
p['useRigid'] = True
p['useAffine'] = False                               # True only if an affine registration is asked for
p['useScaleVersor3D'] = False                        # True only for a similarity registration: rotation, translation and one uniform scale (7 degrees of freedom); useRigid stays True
p['initializeTransformMode'], p['samplingPercentage'] = 'useGeometryAlign', 0.2    # keep both: right also when the images are far apart
initial_transform_name = 'CHOOSE'                    # replace CHOOSE: 'MyStart' = start from this transform loaded in script 1 (initial transform); None (no quotes) when the user gives no initial transform
also_move = []                                       # ['MyModel'] = names of other nodes that belong to the moving image and go under the transform too
write_value = None                                   # 'angle' (rotation in degrees) or 'distance' (shift in mm) = write this number to write_path
write_path = r'C:\data\out\result.txt'
if initial_transform_name:
    p['initialTransform'] = slicer.util.getNode(initial_transform_name).GetID()
    p['initializeTransformMode'] = 'Off'
cli = slicer.cli.runSync(slicer.modules.brainsfit, None, p)
print('STATUS', cli.GetStatusString(), cli.GetErrorText()[-300:])
slicer.mrmlScene.RemoveNode(cli)
moving.SetAndObserveTransformNodeID(t.GetID())       # the moving image is now under the transform: aligned
for name in also_move:
    slicer.util.getNode(name).SetAndObserveTransformNodeID(t.GetID())
M = slicer.util.arrayFromTransformMatrix(t)
distance = float((M[:3, 3] ** 2).sum() ** 0.5)
scale = float(abs(np.linalg.det(M[:3, :3])) ** (1.0 / 3.0))
angle = float(np.degrees(np.arccos(np.clip((np.trace(M[:3, :3]) / scale - 1) / 2, -1, 1))))
if write_value:
    with open(write_path, 'w') as f:
        f.write(str({'angle': angle, 'distance': distance}[write_value]))
print('DONE', t.GetName(), 'translation', M[:3, 3], 'shift distance mm', distance, 'rotation angle deg', angle, 'scale', scale)
```

`STATUS Completed` and then `DONE` mean the registration is finished and applied: reply with the printed values and do not run it again. Do not call `HardenTransform()`: the moving image must stay under the transform. The fixed image is never put under a transform.

These do NOT exist: `slicer.modules.brainsfit.logic().Register`, `slicer.util.registerVolumes`, `slicer.modules.generalregistration`, `import BRAINSFit`, `slicer.mrmlScene.getNode`.
