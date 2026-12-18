---
description: Use when the user wants a volume cropped to an ROI box or resampled to a new voxel spacing (whole volume or a region), producing a new volume and leaving the original unchanged
category: volume_processing
sources: esc-0004, esc-0006
---
Crop Volume works through a parameters node and the module logic. Create a `vtkMRMLCropVolumeParametersNode`, set the input volume ID and the ROI ID, then call `slicer.modules.cropvolume.logic().Apply(params)`. Apply makes a **new** output volume and leaves the input as it was. Get the output with `slicer.mrmlScene.GetNodeByID(params.GetOutputVolumeNodeID())` and rename it as the user wants.

- Plain crop: `params.SetVoxelBased(True)` keeps the original voxels and spacing.
- Resample: `params.SetVoxelBased(False)`. `params.SetSpacingScalingConst(f)` takes **one float**. It is a scale factor, not a spacing and not a list. Output spacing = input spacing x `f`. With `params.SetIsotropicResampling(True)`, every axis gets the smallest input spacing x `f`. For a target spacing `t` in mm, use `f = t / min(vol.GetSpacing())`.
- To resample the whole volume, build the ROI from the volume bounds. `GetRASBounds(b)` fills `[xmin, xmax, ymin, ymax, zmin, zmax]`. Center is the midpoint of each pair; size is the difference of each pair.
- Call `slicer.modules.cropvolume.logic()` directly. These do NOT exist or do not work: `slicer.modules.cropvol`, `import slicer.modules.cropvolume`, `logic.CropVolumeByROI`, `SlicerCore`, `params.UpdateReferences()`, `params.GetOutputVolumeNode()` before Apply, `SetSpacingScalingConst([..])`, `vtk.vtkInterpolateLinear`.
- Do everything in one script, because variables are lost between calls. If a script fails after loading, fetch existing nodes with `slicer.util.getNode(name)` instead of loading the file again.

```python
import numpy as np
vol = slicer.util.loadVolume(path)
vol.SetName('MyVolume')
orig = slicer.util.arrayFromVolume(vol).copy()
b = [0]*6
vol.GetRASBounds(b)
roi = slicer.mrmlScene.AddNewNodeByClass('vtkMRMLMarkupsROINode', 'MyROI')
roi.SetCenter((b[0]+b[1])/2, (b[2]+b[3])/2, (b[4]+b[5])/2)
roi.SetSize(b[1]-b[0], b[3]-b[2], b[5]-b[4])   # or the box the user gave
params = slicer.mrmlScene.AddNewNodeByClass('vtkMRMLCropVolumeParametersNode')
params.SetInputVolumeNodeID(vol.GetID())
params.SetROINodeID(roi.GetID())
params.SetVoxelBased(False)          # True for a plain crop
params.SetIsotropicResampling(True)
params.SetSpacingScalingConst(3.0 / min(vol.GetSpacing()))   # target spacing / smallest input spacing
slicer.modules.cropvolume.logic().Apply(params)
out = slicer.mrmlScene.GetNodeByID(params.GetOutputVolumeNodeID())
out.SetName('MyResampledVolume')
slicer.mrmlScene.RemoveNode(roi)   # only if the user did not want to keep the box
b2 = [0]*6
out.GetRASBounds(b2)
print(out.GetImageData().GetDimensions(), out.GetSpacing(), b, b2)
print(np.array_equal(orig, slicer.util.arrayFromVolume(vol)), vol.GetSpacing(), out.GetID() != vol.GetID())
print([n.GetName() for n in slicer.util.getNodesByClass('vtkMRMLScalarVolumeNode')])
```

Before replying, confirm: the output is a separate node with the requested name; its spacing is the requested one; its bounds match the ROI (or the original's bounds for a whole-volume resample); the original array and spacing are unchanged; and each volume name appears only once. A plain crop keeps whole voxels, so the result can be about one voxel smaller than the box on each axis. That is normal.
