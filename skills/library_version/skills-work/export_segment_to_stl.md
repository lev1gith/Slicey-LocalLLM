---
description: Use when the user wants one or more segments of a segmentation exported as closed-surface STL or OBJ files
category: export
sources: 38
---
Export segment surfaces with `slicer.vtkSlicerSegmentationsModuleLogic.ExportSegmentsClosedSurfaceRepresentationToFiles(folder, segNode, ids, "STL", True, 1.0, False)`.

Arguments, in order:
- `folder`: a destination **folder**, not a file path.
- `segNode`: the segmentation node.
- `ids`: a `vtk.vtkStringArray` of segment ID strings. Not a Python list, numpy array or index.
- format: `"STL"` or `"OBJ"`.
- `True` for LPS coordinates, `False` for RAS.
- scale factor.
- `True` to merge all segments into one file.

Find segment IDs on the segmentation object: `s = segNode.GetSegmentation()`, then `s.GetSegmentIdBySegmentName(name)`. `segNode` has no `GetSegmentIdBySegmentName`, and `s` has no `GetName`.

The export writes `<segmentationNodeName>_<segmentName>.stl` into the folder. The script below then renames that file to the path the user asked for; keep those lines.

These do NOT exist: `segNode.GetSegments()`, `slicer.util.exportSegmentationSurface`, `slicer.modules.stl`. Do not write the STL yourself with `vtkSTLWriter` or `write_text_file`.

```python
# script 1: only put the nodes in the scene
segNode = slicer.util.loadSegmentation(r'C:\data\file.nrrd')
segNode.SetName("MySegmentation")
print('LOADED', segNode.GetName(), segNode.GetID())
```

```python
# script 2: send after the LOADED line; after an error fix and resend only this script
import os, vtk
outPath = r'C:\out\my_segment.stl'   # the file the user asked for
folder = os.path.dirname(outPath)
segNode = slicer.util.getNode("MySegmentation")
s = segNode.GetSegmentation()
print([s.GetSegment(i).GetName() for i in s.GetSegmentIDs()])
segNode.CreateClosedSurfaceRepresentation()
segId = s.GetSegmentIdBySegmentName("MySegment")
ids = vtk.vtkStringArray()
ids.InsertNextValue(segId)
ok = slicer.vtkSlicerSegmentationsModuleLogic.ExportSegmentsClosedSurfaceRepresentationToFiles(
    folder, segNode, ids, "STL", True, 1.0, False)
written = os.path.join(folder, segNode.GetName() + "_" + s.GetSegment(segId).GetName() + ".stl")
print(ok, os.listdir(folder))
os.replace(written, outPath)
r = vtk.vtkSTLReader()
r.SetFileName(outPath)
r.Update()
print('DONE', outPath, os.path.exists(outPath), r.GetOutput().GetNumberOfCells(), 'cells')
```

If `segId` is empty, the segment name is wrong. Copy the exact name from the printed list. Report success only if the file exists at the requested path and the reader finds more than zero cells.
