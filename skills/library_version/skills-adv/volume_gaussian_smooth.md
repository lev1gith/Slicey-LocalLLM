---
description: Use when the user wants a volume or image smoothed, blurred or denoised with a Gaussian (sigma in mm) or median filter into a new volume
category: process
sources: 69
---
Filter volumes with SimpleITK through `sitkUtils`; it keeps the geometry and takes sigma in millimeters. Don't use `scipy.ndimage` on the raw scalars, and don't build the output with `vol.GetImageData().GetPointData().GetScalars()`. The result goes into a new, empty volume node, so the original stays unchanged.

```python
# script 2: send after the LOADED line of the loading script
import SimpleITK as sitk
import sitkUtils
vol = slicer.util.getNode('MyVolume')
out = slicer.mrmlScene.AddNewNodeByClass('vtkMRMLScalarVolumeNode', 'MyVolume Smoothed')
print('CREATED', out.GetName(), out.GetID())
image = sitkUtils.PullVolumeFromSlicer(vol)
smoothed = sitk.SmoothingRecursiveGaussian(image, 1.5)   # sigma in mm; for median: sitk.Median(image, [1, 1, 1])
sitkUtils.PushVolumeToSlicer(smoothed, out)
a = slicer.util.arrayFromVolume(out)
print('DONE', out.GetName(), a.shape, float(a.min()), float(a.max()))
```

When `DONE` is printed with the same shape as the input, the task is finished: reply. After an error, get the output node with `slicer.util.getNode('MyVolume Smoothed')` instead of creating it again.
