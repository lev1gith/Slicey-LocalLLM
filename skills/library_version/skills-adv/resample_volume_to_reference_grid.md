---
description: Use when the user wants a volume resampled onto the voxel grid (geometry, size, spacing, orientation) of another reference volume, without registration, into a new volume
category: transform
sources: 138
---
Load both volumes in a first script of its own, then send this script once:

```python
# script 2: send after the LOADED line
vol = slicer.util.getNode('MyMoving')
ref = slicer.util.getNode('MyReference')
out = slicer.mrmlScene.AddNewNodeByClass('vtkMRMLScalarVolumeNode', 'MyResampled')
p = {}
p['inputVolume'] = vol.GetID()
p['referenceVolume'] = ref.GetID()
p['outputVolume'] = out.GetID()
p['interpolationMode'] = 'Linear'          # also 'NearestNeighbor' (label maps), 'BSpline', 'WindowedSinc'
cli = slicer.cli.runSync(slicer.modules.brainsresample, None, p)
print('STATUS', cli.GetStatusString(), cli.GetErrorText()[-300:])
slicer.mrmlScene.RemoveNode(cli)
print('DONE', out.GetName(), out.GetImageData().GetDimensions(), 'reference', ref.GetImageData().GetDimensions())
```

When `DONE` shows the same dimensions as the reference, the task is finished: reply and do not run it again. A transform that the input volume is under is applied during resampling. This recipe is for resampling without a transform; when the image must be moved by a transform (a shift, a rotation, a transform file), use only the recipe `resample_volume_with_transform`.

These do NOT exist: `slicer.util.resampleVolume`, `vol.ResampleTo`, `slicer.modules.volumes.logic().ResampleVolumeToReferenceVolume` as a way to make a new volume, `slicer.modules.resamplevolume`.
