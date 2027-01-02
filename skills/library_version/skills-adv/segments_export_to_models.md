---
description: Use when the user wants the segments of a segmentation exported to model nodes (surface meshes) in a subject hierarchy folder, or the closed surface representation created with a closed surface conversion parameter set: surface smoothing turned off (Smoothing factor 0) or decimated (Decimation factor 0.5); for example export all of its segments to model nodes, into a folder named Models
category: segment
sources: 160, 162, 335
---
Load the segmentation in a first script of its own (`seg = slicer.util.loadSegmentation(path)`, `seg.SetName(...)`, print `LOADED`). Each block below is a complete second script; send only the one that was asked for.

**Export all segments to models in a folder:**

```python
seg = slicer.util.getNode('MySegmentation')
sh = slicer.mrmlScene.GetSubjectHierarchyNode()
folder = sh.CreateFolderItem(sh.GetSceneItemID(), 'MyFolder')
slicer.modules.segmentations.logic().ExportAllSegmentsToModels(seg, folder)
print('DONE models', [m.GetName() for m in slicer.util.getNodesByClass('vtkMRMLModelNode') if not m.GetHideFromEditors()])
```

**Closed surface with a conversion parameter (without smoothing, or decimated):**

```python
parameter_name = 'Smoothing factor'    # 'Smoothing factor' (0.0 = surface smoothing off) or 'Decimation factor' (0.5 = half of the triangles are removed)
parameter_value = '0.0'                # the value as a string
seg = slicer.util.getNode('MySegmentation')
seg.GetSegmentation().SetConversionParameter(parameter_name, parameter_value)    # set before creating the surface
seg.RemoveClosedSurfaceRepresentation()
seg.CreateClosedSurfaceRepresentation()
import vtk
for sid in seg.GetSegmentation().GetSegmentIDs():
    surface = vtk.vtkPolyData()
    seg.GetClosedSurfaceRepresentation(sid, surface)
    print(seg.GetSegmentation().GetSegment(sid).GetName(), surface.GetNumberOfCells(), 'triangles')
print('DONE', parameter_name, seg.GetSegmentation().GetConversionParameter(parameter_name))
```

When `DONE` is printed the task is finished: reply and do not run the script again.

These do NOT exist: `seg.ExportToModels`, `slicer.util.exportSegmentsToModels`, `seg.SetSmoothingFactor`, `seg.GetSegmentation().SetSmoothingFactor`.
