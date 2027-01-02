---
description: Use when the user wants a volume cropped or cut to a box, region of interest (ROI), cube or sub-volume, for example around the middle of the image or a given center
category: process
sources: 74
---
Cropping needs an ROI box and the Crop Volume module's logic. The result is a new volume; the input stays unchanged. The middle of an image is the center of its RAS bounds.

```python
# script 2: send after the LOADED line of the loading script
vol = slicer.util.getNode('MyVolume')
b = [0.0] * 6
vol.GetRASBounds(b)
center = [(b[0] + b[1]) / 2, (b[2] + b[3]) / 2, (b[4] + b[5]) / 2]   # or the center the user gave
roi = slicer.mrmlScene.AddNewNodeByClass('vtkMRMLMarkupsROINode', 'MyCropBox')
roi.SetCenter(center)
roi.SetSize(40, 40, 40)                 # full edge lengths in mm
out = slicer.mrmlScene.AddNewNodeByClass('vtkMRMLScalarVolumeNode', 'MyVolume Cropped')
p = slicer.mrmlScene.AddNewNodeByClass('vtkMRMLCropVolumeParametersNode')
p.SetInputVolumeNodeID(vol.GetID())
p.SetROINodeID(roi.GetID())
p.SetOutputVolumeNodeID(out.GetID())
p.SetVoxelBased(True)                   # keep the original voxels, no resampling
slicer.modules.cropvolume.logic().Apply(p)
print('DONE', out.GetName(), out.GetImageData().GetDimensions(), out.GetSpacing())
```

When `DONE` is printed with the new dimensions, the cropped volume exists: do not crop again. If the user wants it saved, send one more script: `slicer.util.saveNode(slicer.util.getNode('MyVolume Cropped'), r'C:\data\out\cropped.nrrd')` and print the result.

These do NOT exist: `slicer.util.cropVolume`, `vol.Crop`, `slicer.modules.cropvolume.logic().CropVolume(vol, roi)`.
