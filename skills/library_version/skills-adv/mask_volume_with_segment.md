---
description: Use when the user wants a new volume made from an image and a segment: a masked copy of the volume in which the voxels outside (or inside) a segment are set to a fill value, blanked or removed (blank out a segment in the image: a copy named by the user where every voxel inside the segment is set to 0 and everything else keeps its value, leave the original unchanged), a binary mask volume on the grid of the image (for example 255 inside the segment and 0 everywhere else), or the image cropped to the bounding box of the segment with everything outside the segment set to 0 (cut a structure out of the image)
category: segment
sources: 159, 302, 319, 320
---
Load the volume and the segmentation in a first script of its own, then send this script once. Change only the names and the three settings. The original volume stays unchanged; the result is a new volume in the scene with the geometry of the image.

```python
# script 2: send after the LOADED line
import vtk, numpy as np
outside_value = -1000        # value for every voxel outside the segment; None keeps the image values there
inside_value = None          # value for every voxel inside the segment; None keeps the image values there
crop_to_segment = False      # True: crop the new volume to the bounding box of the segment (no padding, same voxel size, same position in space)
vol = slicer.util.getNode('MyVolume')
seg = slicer.util.getNode('MySegmentation')
sid = seg.GetSegmentation().GetSegmentIdBySegmentName('MySegment')
inside = slicer.util.arrayFromSegmentBinaryLabelmap(seg, sid, vol) > 0
arr = slicer.util.arrayFromVolume(vol).copy()
if outside_value is not None:
    arr[~inside] = outside_value
if inside_value is not None:
    arr[inside] = inside_value
out = slicer.modules.volumes.logic().CloneVolume(slicer.mrmlScene, vol, 'MyMaskedVolume')
if crop_to_segment:
    idx = np.argwhere(inside)
    lo = idx.min(0)
    hi = idx.max(0) + 1
    arr = arr[lo[0]:hi[0], lo[1]:hi[1], lo[2]:hi[2]]
    m = vtk.vtkMatrix4x4()
    vol.GetIJKToRASMatrix(m)
    out.SetOrigin(m.MultiplyPoint([float(lo[2]), float(lo[1]), float(lo[0]), 1.0])[:3])
slicer.util.updateVolumeFromArray(out, arr)
print('DONE', out.GetName(), out.GetClassName(), 'size', arr.shape[::-1], 'origin', out.GetOrigin(), int(inside.sum()), 'voxels inside the segment', 'min', arr.min(), 'max', arr.max())
```

| Request | settings |
|---|---|
| keep the image inside the segment, fill value -1000 outside | `outside_value = -1000`, `inside_value = None` |
| blank out the segment: 0 inside, the rest keeps its value | `outside_value = None`, `inside_value = 0` |
| binary mask volume, 255 inside the segment and 0 elsewhere | `outside_value = 0`, `inside_value = 255` |
| cut the structure out: cropped to the segment, 0 outside it | `outside_value = 0`, `inside_value = None`, `crop_to_segment = True` |

When `DONE` is printed the new volume exists: reply and do not run it again (that would add a second copy).

The new volume is always made with `CloneVolume` from the image, so it has the image's spacing, origin and directions; a volume made with `AddNewNodeByClass` would lie at the wrong place. These do NOT exist: `slicer.util.maskVolume`, `vol.ApplyMask`, `seg.MaskVolume`, `slicer.modules.segmentations.logic().MaskVolume`.
