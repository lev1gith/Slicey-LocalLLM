---
description: Use when the user wants one or more segments of a segmentation exported as a closed-surface STL or OBJ file
category: export
sources: 38
---
Segments are stored in `segNode.GetSegmentation()`. List them with `GetNumberOfSegments()`, `GetNthSegment(i).GetName()` and `GetNthSegmentID(i)`. Get an ID from a name with `GetSegmentIdBySegmentName(name)`. Create surfaces with `segNode.CreateClosedSurfaceRepresentation()`. Export with `slicer.vtkSlicerSegmentationsModuleLogic.ExportSegmentsClosedSurfaceRepresentationToFiles(folder, segNode, segmentIds, "STL", True, 1.0, False)`. After the format come: LPS coordinates (True) or RAS (False), size scale, and merge into one file.

These do NOT exist: `segNode.GetSegments()`, `getNumberLabels`, `labelName`, `slicer.mrmlClosedSurfaceRepresentation`, `slicer.util.exportSegmentationSurface`, `slicer.util.createDefaultSurfaceRepresentation`, `slicer.modules.stl`.

The export names each file `<segmentationNodeName>_<segmentName>.stl` inside the folder. If the user wants another file name, rename it with `os.replace`. If the file is not where you expect, print `os.listdir(folder)`.

```python
import os, vtk
segNode = slicer.util.getNode("MySegmentation")
s = segNode.GetSegmentation()
print([s.GetNthSegment(i).GetName() for i in range(s.GetNumberOfSegments())])
segNode.CreateClosedSurfaceRepresentation()
segId = s.GetSegmentIdBySegmentName("MySegment")
ids = vtk.vtkStringArray(); ids.InsertNextValue(segId)
ok = slicer.vtkSlicerSegmentationsModuleLogic.ExportSegmentsClosedSurfaceRepresentationToFiles(
    folder, segNode, ids, "STL", True, 1.0, False)
written = os.path.join(folder, segNode.GetName() + "_" + s.GetSegment(segId).GetName() + ".stl")
os.replace(written, outPath)
r = vtk.vtkSTLReader(); r.SetFileName(outPath); r.Update()
print(ok, r.GetOutput().GetNumberOfCells())
```

An empty `segId` means the segment name is wrong. Pick the exact name from the printed list. Tell the user it worked only if the file exists and the reader finds more than zero cells.
