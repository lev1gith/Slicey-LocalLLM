---
description: Use when the user wants the geometry of an existing segmentation changed to the geometry of another volume: set the reference image geometry of the segmentation to the geometry of a volume (make that volume its source geometry, the segments keep their voxels), or resample the segments so that their binary labelmaps are on the grid of that volume (for example a coarser 2 mm grid)
category: segment
sources: 342, 343
---
Use these two scripts as they are. Change only the paths, the names and `resample_segments`; keep every other line.

```python
# script 1: only put the nodes in the scene (a label map file loaded "as a segmentation" also uses loadSegmentation)
vol = slicer.util.loadVolume(r'C:\data\image.nrrd')
vol.SetName('MyVolume')
seg = slicer.util.loadSegmentation(r'C:\data\my.seg.nrrd')
seg.SetName('MySegmentation')
print('LOADED', vol.GetName(), vol.GetClassName(), seg.GetName(), seg.GetClassName())
```

```python
# script 2: send after the LOADED line; after an error fix and resend only this script
import numpy as np
resample_segments = False      # False: only set the reference image geometry, the segments keep their voxels. True: also resample every segment onto the grid of the volume
vol = slicer.util.getNode('MyVolume')
seg = slicer.util.getNode('MySegmentation')
s = seg.GetSegmentation()
masks = {sid: slicer.util.arrayFromSegmentBinaryLabelmap(seg, sid, vol) for sid in s.GetSegmentIDs()}     # every segment on the grid of the volume
seg.SetReferenceImageGeometryParameterFromVolumeNode(vol)
if resample_segments:
    for sid, mask in masks.items():
        slicer.util.updateSegmentBinaryLabelmapFromArray(mask.astype(np.uint8), seg, sid, vol)
labelmap = slicer.vtkOrientedImageData()
seg.GetBinaryLabelmapRepresentation(s.GetSegmentIDs()[0], labelmap)
print('DONE reference geometry:', s.GetConversionParameter('Reference image geometry'))
print('volume spacing', vol.GetSpacing(), 'segment labelmap spacing', labelmap.GetSpacing(), 'voxels per segment on the volume grid', {s.GetSegment(sid).GetName(): int(m.sum()) for sid, m in masks.items()})
```

When the `DONE` line is printed the task is finished: reply with the printed spacing values and do not run another script. With `resample_segments = True` the segment labelmap spacing equals the volume spacing; with `False` the segments are untouched and only the reference geometry changes.

`SetReferenceImageGeometryParameterFromVolumeNode` takes the volume node itself, not its name or ID. These do NOT exist: `seg.SetGeometry`, `seg.ResampleToVolume`, `seg.SetSourceGeometry`, `seg.GetReferenceImageNode`, `slicer.util.resampleSegmentation`.
