---
description: Use when the user wants a number that compares two segments, of one segmentation or of two segmentations, without changing them: the Dice coefficient (how much they overlap), the Jaccard index (intersection over union), the Hausdorff distance (maximum) between them, or the mean intensity of an image in the part of one segment that is not in the other (does not overlap), written to a file
category: measure
sources: 191, 361, 362, 363, 366
---
Load every file in a first script of its own that only loads, sets the names and prints `LOADED` (`slicer.util.loadSegmentation(path)`, `slicer.util.loadVolume(path)`). Then send this script once; change only the names, `volume_name`, `wanted` and the file path. The segments are only read, never changed.

```python
# script 2: send after the LOADED line
import numpy as np
from scipy.spatial import cKDTree
seg_a = slicer.util.getNode('MySegmentationA')
seg_b = slicer.util.getNode('MySegmentationA')        # the same name twice when both segments are in one segmentation
id_a = seg_a.GetSegmentation().GetSegmentIdBySegmentName('MySegmentA')
id_b = seg_b.GetSegmentation().GetSegmentIdBySegmentName('MySegmentB')
volume_name = None                                    # 'MyVolume' only when an intensity of that image is asked for
tmp = None
if volume_name:
    grid = slicer.util.getNode(volume_name)
else:
    tmp = slicer.mrmlScene.AddNewNodeByClass('vtkMRMLLabelMapVolumeNode', 'TempGrid')
    slicer.modules.segmentations.logic().ExportAllSegmentsToLabelmapNode(seg_a, tmp, slicer.vtkSegmentation.EXTENT_REFERENCE_GEOMETRY)
    grid = tmp
a = slicer.util.arrayFromSegmentBinaryLabelmap(seg_a, id_a, grid) > 0       # both segments as masks on one common grid
b = slicer.util.arrayFromSegmentBinaryLabelmap(seg_b, id_b, grid) > 0
spacing = np.array(grid.GetSpacing())
pa = np.argwhere(a)[:, ::-1] * spacing                # voxel positions in mm
pb = np.argwhere(b)[:, ::-1] * spacing
results = {'dice': 2.0 * (a & b).sum() / (a.sum() + b.sum()),
           'jaccard': (a & b).sum() / (a | b).sum(),
           'hausdorff_mm': max(cKDTree(pb).query(pa)[0].max(), cKDTree(pa).query(pb)[0].max()),
           'overlap_voxels': int((a & b).sum())}
if volume_name:
    arr = slicer.util.arrayFromVolume(grid)
    results['mean_in_a_not_b'] = arr[a & ~b].mean()
    results['mean_in_b_not_a'] = arr[b & ~a].mean()
    results['mean_in_overlap'] = arr[a & b].mean()
if tmp:
    slicer.mrmlScene.RemoveNode(tmp)
wanted = 'dice'                                       # 'dice', 'jaccard', 'hausdorff_mm', 'overlap_voxels', 'mean_in_a_not_b', 'mean_in_b_not_a' or 'mean_in_overlap'
with open(r'C:\data\out\result.txt', 'w') as f:
    f.write(str(float(results[wanted])))
print('DONE written', wanted, float(results[wanted]), '| all:', results)
```

When `DONE` is printed the file is written: reply with the number and do not run it again.

Notes: each segment is read from its own segmentation node (`seg_a`, `seg_b`); reading both segments from one node when they are in two files gives a wrong Dice. These do NOT exist: `slicer.util.arrayFromSegment`, `seg.GetDiceCoefficient`, `slicer.modules.segmentcomparison`, `vtk.vtkHausdorffDistance`, `s.GetSegmentMask`.
