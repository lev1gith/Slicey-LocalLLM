---
description: Use when the user wants a structure segmented from a volume by a threshold and cleaned up in one go: all voxels brighter (or darker) than a value put into a new segment, only the largest island (largest connected piece) of it kept, and the segmentation saved to a file; for example segment the head, the body or the bone
category: segment
sources: 170
---
Use these two scripts as they are; change only the paths, the names and the threshold. Do not mix in lines from other recipes.

```python
# script 1: load the volume and create the empty segmentation
vol = slicer.util.loadVolume(r'C:\data\ct.nrrd')
vol.SetName('MyVolume')
seg = slicer.mrmlScene.AddNewNodeByClass('vtkMRMLSegmentationNode', 'MySegmentation')
seg.CreateDefaultDisplayNodes()
seg.SetReferenceImageGeometryParameterFromVolumeNode(vol)
print('LOADED', vol.GetName(), 'CREATED', seg.GetName())
```

```python
# script 2: send after the LOADED line
import numpy as np
from scipy import ndimage
vol = slicer.util.getNode('MyVolume')
seg = slicer.util.getNode('MySegmentation')
arr = slicer.util.arrayFromVolume(vol)
mask = arr > 30                                    # brighter than 30; a range: (arr >= 100) & (arr <= 400)
lab, n = ndimage.label(mask)
largest = (lab == np.argmax(np.bincount(lab.ravel())[1:]) + 1).astype(np.uint8)    # only the largest island
sid = seg.GetSegmentation().AddEmptySegment('MySegment', 'MySegment')
slicer.util.updateSegmentBinaryLabelmapFromArray(largest, seg, sid, vol)
print('SAVED', slicer.util.saveNode(seg, r'C:\data\out\result.seg.nrrd'))          # only if a file is asked for
print('DONE', int(mask.sum()), 'voxels above the threshold in', n, 'islands; kept', int(largest.sum()))
```

When `DONE` is printed the segment exists and the file is saved: reply and do not run script 2 again (that would add a second segment).

These do NOT exist: `slicer.util.arrayFromSegment`, `seg.KeepLargestIsland`, `vtk.vtkOrientedImageData`.
