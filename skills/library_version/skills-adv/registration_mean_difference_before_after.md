---
description: Use when the user wants to know how much an image registration improves the match: the mean absolute difference (MAD) to the fixed image before the registration (moving image only resampled onto the grid of the fixed image) and again after a rigid registration, both written to a file, before first and after second
category: transform
sources: 260
---
Load the two images in a first script of its own (`slicer.util.loadVolume(path)`, `SetName`, print `LOADED`). Then send this script once, as it is; change only the names and the path. It takes a few seconds.

```python
# script 2: send after the LOADED line
import numpy as np
fixed = slicer.util.getNode('MyFixed')
moving = slicer.util.getNode('MyMoving')
output_path = r'C:\data\out\difference.txt'

# before: the moving image resampled on the grid of the fixed image, no registration
before_vol = slicer.mrmlScene.AddNewNodeByClass('vtkMRMLScalarVolumeNode', 'Moving Before')
p = {}
p['inputVolume'] = moving.GetID()
p['referenceVolume'] = fixed.GetID()
p['outputVolume'] = before_vol.GetID()
p['interpolationMode'] = 'Linear'
cli = slicer.cli.runSync(slicer.modules.brainsresample, None, p)
print('RESAMPLE', cli.GetStatusString(), cli.GetErrorText()[-300:])
slicer.mrmlScene.RemoveNode(cli)

# after: rigid registration; outputVolume is the registered image on the grid of the fixed image
t = slicer.mrmlScene.AddNewNodeByClass('vtkMRMLLinearTransformNode', 'Moving Rigid')
after_vol = slicer.mrmlScene.AddNewNodeByClass('vtkMRMLScalarVolumeNode', 'Moving After')
p = {}
p['fixedVolume'] = fixed.GetID()
p['movingVolume'] = moving.GetID()
p['linearTransform'] = t.GetID()
p['outputVolume'] = after_vol.GetID()
p['useRigid'] = True
p['initializeTransformMode'] = 'useGeometryAlign'
p['samplingPercentage'] = 0.2
cli = slicer.cli.runSync(slicer.modules.brainsfit, None, p)
print('REGISTRATION', cli.GetStatusString(), cli.GetErrorText()[-300:])
slicer.mrmlScene.RemoveNode(cli)

f = slicer.util.arrayFromVolume(fixed).astype(float)
before = float(np.abs(slicer.util.arrayFromVolume(before_vol).astype(float) - f).mean())
after = float(np.abs(slicer.util.arrayFromVolume(after_vol).astype(float) - f).mean())
with open(output_path, 'w') as out_file:
    out_file.write('before: ' + str(round(before, 3)) + '\nafter: ' + str(round(after, 3)) + '\n')
print('DONE mean absolute difference before', before, 'after', after, 'written to', output_path)
```

When `DONE` is printed the file is written and the task is finished: reply with the two numbers; never run the script twice. The arrays can only be subtracted because all three volumes are on the grid of the fixed image; never subtract the array of the moving image itself.

These do NOT exist: `slicer.util.resampleVolume`, `slicer.modules.brainsfit.logic().Register`, `slicer.util.registerVolumes`.
