---
description: Use when the user wants only the largest or biggest island (largest connected component, biggest piece) of a segment kept and the smaller islands removed, also when what is left is then exported or saved as an STL file
category: segment
sources: 13
---
Use these two scripts as they are. Change only the path, the names and the number; keep every other line. Send script 1, and when its `LOADED` line comes back send script 2 right away: no checking, listing or `dir()` calls in between.

```python
# script 1: only put the nodes in the scene
seg = slicer.util.loadSegmentation(r'C:\data\my.seg.nrrd')
seg.SetName('MySegmentation')
print('LOADED', seg.GetName(), seg.GetID(), [seg.GetSegmentation().GetSegment(i).GetName() for i in seg.GetSegmentation().GetSegmentIDs()])
```

```python
# script 2: send after the LOADED line; after an error fix and resend only this script
import vtk, numpy as np
from vtk.util import numpy_support as ns
from scipy import ndimage
L = slicer.vtkSlicerSegmentationsModuleLogic
stl_file = None                  # r'C:\data\out\result.stl' if the user wants what is left exported (saved) as an STL file; None otherwise
seg = slicer.util.getNode('MySegmentation')
s = seg.GetSegmentation()
sid = s.GetSegmentIdBySegmentName('MySegment')
lm = slicer.vtkOrientedImageData()
seg.GetBinaryLabelmapRepresentation(sid, lm)
mask = ns.vtk_to_numpy(lm.GetPointData().GetScalars()).reshape(lm.GetDimensions()[::-1]) > 0
lab, n = ndimage.label(mask)
sizes = np.bincount(lab.ravel())
largest = np.argmax(sizes[1:]) + 1          # number of the island with the most voxels
result = lab == largest
out = slicer.vtkOrientedImageData()
out.DeepCopy(lm)
out.GetPointData().SetScalars(ns.numpy_to_vtk(result.astype(np.uint8).ravel(), deep=True, array_type=vtk.VTK_UNSIGNED_CHAR))
target = sid
L.SetBinaryLabelmapToSegment(out, seg, target, L.MODE_REPLACE)
print('DONE: result is saved in the scene as segment', s.GetSegment(target).GetName(), '- no file to write.', int(mask.sum()), '->', int(result.sum()), 'voxels', [s.GetSegment(i).GetName() for i in s.GetSegmentIDs()])
if stl_file:
    seg.CreateClosedSurfaceRepresentation()
    surface = vtk.vtkPolyData()
    seg.GetClosedSurfaceRepresentation(target, surface)
    writer = vtk.vtkSTLWriter()
    writer.SetFileName(stl_file)
    writer.SetInputData(surface)
    print('SAVED', writer.Write() == 1, stl_file)
```

This changes the segment itself. Only if the user asks for the result as a separate segment, replace the `target` line with `target = s.AddEmptySegment('', 'MyNewSegment', [0.0, 0.5, 1.0])`. When the result shows the `DONE` line, the task is finished: reply with the printed numbers and do not run the script again.

The `largest` and `result` lines must both stay. `L` is a class, used without `()`. These do NOT exist: `vtk.vtkOrientedImageData`, `slicer.util.arrayFromSegment`, `segment.GetData()`.
