---
description: Use when the user wants segments created from intensity ranges (thresholds) of a volume, one segment per range: a segment for intensities from one value through another, everything brighter or darker than a value, an automatic threshold chosen with Otsu's method, or a second segment that is a thresholded segment shrunk or grown by some mm while the first stays unchanged; separate segments such as Air for intensities -1000 through -201 and Dense Tissue for intensities 400 through 800, also when both segments are then exported to a label map volume and that label map is saved
category: segment
sources: 11, 12, 79, 80, 165, 166
---
Use these two scripts as they are. Change only the path, the names and the numbers; keep every other line. Send script 1, and when its `LOADED` line comes back send script 2 right away: no checking, listing or `dir()` calls in between.

```python
# script 1: only put the nodes in the scene
vol = slicer.util.loadVolume(r'C:\data\ct.nrrd')
vol.SetName('MyVolume')
seg = slicer.mrmlScene.AddNewNodeByClass('vtkMRMLSegmentationNode', 'MySegmentation')
seg.CreateDefaultDisplayNodes()
seg.SetReferenceImageGeometryParameterFromVolumeNode(vol)
print('LOADED', vol.GetName(), vol.GetID(), 'CREATED', seg.GetName(), seg.GetID())
```

```python
# script 2: send after the LOADED line; after an error fix and resend only this script
import numpy as np
vol = slicer.util.getNode('MyVolume')
seg = slicer.util.getNode('MySegmentation')
arr = slicer.util.arrayFromVolume(vol)
for name, lo, hi in [('MySegmentA', 10, 90), ('MySegmentB', 150, 250)]:   # one entry per segment; both limits are included
    sid = seg.GetSegmentation().AddEmptySegment(name, name)
    mask = ((arr >= lo) & (arr <= hi)).astype(np.uint8)
    slicer.util.updateSegmentBinaryLabelmapFromArray(mask, seg, sid, vol)
    print('DONE', name, int(mask.sum()), 'voxels')
```

When the result shows a `DONE` line for every segment, the task is finished: reply with the printed numbers and do not run the script again. A count of zero means the range lies outside the volume's intensities; print `arr.min(), arr.max()`.

Keep only the largest island (largest connected piece) of a thresholded segment: add these two lines right after its `mask = ...` line, before the segment is written:

```python
from scipy import ndimage
lab, n = ndimage.label(mask)
mask = (lab == np.argmax(np.bincount(lab.ravel())[1:]) + 1).astype(np.uint8)
```

Save the segmentation in one more script: `print('SAVED', slicer.util.saveNode(slicer.util.getNode('MySegmentation'), path))`.

Automatic threshold (Otsu): compute it before the `for` line and use it as a limit, `('MySegment', thr + 1, arr.max())` for the voxels above it:

```python
import SimpleITK as sitk, sitkUtils
otsu = sitk.OtsuThresholdImageFilter()
otsu.Execute(sitkUtils.PullVolumeFromSlicer(vol))
thr = otsu.GetThreshold()
```

A second segment that is the first one shrunk by 2 mm (the first stays unchanged): add after the `for` loop, with `mask` of the first segment and spacing in mm:

```python
from scipy import ndimage
core = (ndimage.distance_transform_edt(mask, sampling=vol.GetSpacing()[::-1]) > 2.0).astype(np.uint8)    # shrink by 2 mm
sid = seg.GetSegmentation().AddEmptySegment('MyCore', 'MyCore')
slicer.util.updateSegmentBinaryLabelmapFromArray(core, seg, sid, vol)
print('DONE MyCore', int(core.sum()), 'voxels')
```

If the user also wants the segments exported to a label map volume (and saved), send this third script once, after the `DONE` lines:

```python
seg = slicer.util.getNode('MySegmentation')
vol = slicer.util.getNode('MyVolume')
lab = slicer.mrmlScene.AddNewNodeByClass('vtkMRMLLabelMapVolumeNode', 'MyLabels')
ok = slicer.modules.segmentations.logic().ExportAllSegmentsToLabelmapNode(seg, lab, slicer.vtkSegmentation.EXTENT_REFERENCE_GEOMETRY)
saved = slicer.util.saveNode(lab, r'C:\data\out\labels.nrrd')   # only if a file is asked for
print('EXPORTED', ok, lab.GetName(), 'SAVED', saved)
```

Script 1 creates the segmentation empty; never add placeholder segments there. Put all segments into the one segmentation node. Pass the nodes `seg` and `vol` to `updateSegmentBinaryLabelmapFromArray`, never `seg.GetSegmentation()`. The mask must be `uint8`, not bool. These do NOT exist: `slicer.util.setReferenceImageGeometryFromVolumeNode`, `slicer.util.addSegmentation`, `import vtk.vtkSlicerSegmentationsModuleLogic`.
