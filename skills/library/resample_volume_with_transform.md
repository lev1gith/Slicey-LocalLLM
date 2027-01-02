---
description: Use when the user wants an image (volume) resampled with a transform, moved by a transform, into a new volume: a transform loaded from a file applied to the image (a linear transform that aligns it, or a deformable BSpline warp transform from a file that corrects the distortion of a distorted image, giving the corrected image on the same voxel grid), or a new translation (shift) or rotation about the center of the volume, resampled onto the voxel grid of a reference image or back onto its own original voxel grid, with linear or nearest-neighbor interpolation, without running a registration; the input volume keeps its voxels and geometry
category: transform
sources: 266, 267, 268, 269
---
Script 1 only loads: the volume(s) with `slicer.util.loadVolume(path)` and `SetName`, and a transform file with `loaded_transform = slicer.util.loadTransform(path)`; it prints `LOADED`. Then send this script once; change only the names and the settings at the top. This one script does everything: it also creates the new transform (shift or rotation about the center) when one is asked for.

```python
# script 2: send after the LOADED line
import vtk
vol = slicer.util.getNode('MyVolume')            # the image that is moved and resampled
ref = slicer.util.getNode('MyVolume')            # the grid of the result: the same volume for "its own grid", or the fixed / reference image
output_name = 'MyResampled'
interpolation = 'Linear'                         # 'Linear' or 'NearestNeighbor' (also 'BSpline', 'WindowedSinc')
transform_from = 'file'                          # 'file' = the transform loaded in script 1 (loaded_transform); 'new' = create a new linear transform here; 'none' = no transform, only resample
new_transform_name = 'MyShift'                   # name of the new transform
translate = (0.0, 0.0, 0.0)                      # for the new transform: shift in mm along R, A, S
rotate_deg = 0.0                                 # for the new transform: rotation in degrees about the center of vol
rotate_axis = (0, 0, 1)                          # S axis (0, 0, 1), A axis (0, 1, 0), R axis (1, 0, 0)

transform = None
if transform_from == 'file':
    transform = loaded_transform
if transform_from == 'new':
    b = [0.0] * 6
    vol.GetRASBounds(b)
    c = [(b[0] + b[1]) / 2, (b[2] + b[3]) / 2, (b[4] + b[5]) / 2]
    v = vtk.vtkTransform()
    v.Translate(translate[0], translate[1], translate[2])
    v.Translate(c[0], c[1], c[2])
    v.RotateWXYZ(rotate_deg, rotate_axis[0], rotate_axis[1], rotate_axis[2])
    v.Translate(-c[0], -c[1], -c[2])
    transform = slicer.mrmlScene.AddNewNodeByClass('vtkMRMLLinearTransformNode', new_transform_name)
    transform.SetMatrixTransformToParent(v.GetMatrix())
out = slicer.mrmlScene.AddNewNodeByClass('vtkMRMLScalarVolumeNode', output_name)
p = {}
p['inputVolume'] = vol.GetID()
p['referenceVolume'] = ref.GetID()
p['outputVolume'] = out.GetID()
if transform:
    p['warpTransform'] = transform.GetID()       # moves the image exactly as putting it under the transform would
p['interpolationMode'] = interpolation
cli = slicer.cli.runSync(slicer.modules.brainsresample, None, p)
print('STATUS', cli.GetStatusString(), cli.GetErrorText()[-300:])
slicer.mrmlScene.RemoveNode(cli)
print('DONE', out.GetName(), out.GetImageData().GetDimensions(), 'moved by', transform.GetName() if transform else 'no transform', 'interpolation', interpolation)
```

`STATUS Completed` and `DONE` mean the new volume exists and the task is finished: reply; never run the script twice. The input volume is not put under the transform and is not hardened, so it stays unchanged. Do not shift voxels with numpy (`np.roll`) and do not copy the volume yourself.

These do NOT exist: `slicer.util.resampleVolume`, `vol.ResampleTo`, `slicer.modules.resamplevolume`, `slicer.modules.volumes.logic().ResampleVolumeToReferenceVolume` as a way to make a new volume, `p['transform']`.
