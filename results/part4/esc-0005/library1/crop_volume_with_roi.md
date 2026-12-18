---
description: Use when the user wants a volume cropped, or cropped and resampled, to an ROI box as a new volume while the original stays unchanged
category: volume_processing
sources: esc-0004
---
Cropping uses a Crop Volume parameters node and the module logic. Create a `vtkMRMLCropVolumeParametersNode`, set the input volume ID and the ROI ID, then call `slicer.modules.cropvolume.logic().Apply(params)`. Apply creates a **new** output volume and does not modify the input. Get the output with `slicer.mrmlScene.GetNodeByID(params.GetOutputVolumeNodeID())` and give it the name the user asked for.

- `params.SetVoxelBased(True)` gives a plain crop that keeps the original voxels and spacing. `params.SetVoxelBased(False)` resamples; with it, `params.SetSpacingScalingConst(s)` scales the spacing and `params.SetIsotropicResampling(True)` makes the spacing equal on all axes.
- Call `slicer.modules.cropvolume.logic()` directly. No import is needed.
- These do NOT exist or do not crop: `slicer.modules.cropvol`, `import slicer.modules.cropvolume`, `logic.CropVolumeByROI`, `SlicerCore`, `params.UpdateReferences()`, `params.GetOutputVolumeNode()` before Apply, `vtk.vtkInterpolateLinear`.
- Put all steps in one script, because variables are lost between calls. If a script fails after loading, get existing nodes with `slicer.util.getNode(name)` instead of loading the file again.

```python
import numpy as np
vol = slicer.util.loadVolume(path)
vol.SetName('MyVolume')
orig = slicer.util.arrayFromVolume(vol).copy()
roi = slicer.mrmlScene.AddNewNodeByClass('vtkMRMLMarkupsROINode', 'MyROI')
roi.SetCenter(1, 2, 3)
roi.SetSize(12, 16, 24)
params = slicer.mrmlScene.AddNewNodeByClass('vtkMRMLCropVolumeParametersNode')
params.SetInputVolumeNodeID(vol.GetID())
params.SetROINodeID(roi.GetID())
params.SetVoxelBased(True)
slicer.modules.cropvolume.logic().Apply(params)
out = slicer.mrmlScene.GetNodeByID(params.GetOutputVolumeNodeID())
out.SetName('MyCroppedVolume')
b = [0]*6
out.GetRASBounds(b)
print(out.GetImageData().GetDimensions(), out.GetSpacing(), b)
print(np.array_equal(orig, slicer.util.arrayFromVolume(vol)), out.GetID() != vol.GetID())
print([n.GetName() for n in slicer.util.getNodesByClass('vtkMRMLScalarVolumeNode')])
```

Before replying, confirm that the output is a separate node with the requested name, that its bounds lie inside the ROI, that the original array is unchanged, and that each volume name appears only once. A plain crop keeps only whole voxels, so the output can be about one voxel smaller than the box on each axis. That is expected.
