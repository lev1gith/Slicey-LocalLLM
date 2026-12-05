---
description: Use when the user wants a volume, label map, model, markups or segmentation file loaded into the scene, optionally under a given node name
category: load
sources: 01, 05, 06
---
Pick the `slicer.util` loader for the file type. It creates the node, fills it with the data and returns it. Keep the returned node, give it the requested name with `SetName`, and print a check.

| Data | Call | Node class |
|---|---|---|
| Image volume (NRRD, NIfTI, MHA...) | `slicer.util.loadVolume(path)` | `vtkMRMLScalarVolumeNode` |
| Label map | `slicer.util.loadLabelVolume(path)` | `vtkMRMLLabelMapVolumeNode` |
| Surface model (STL, OBJ, VTK, PLY) | `slicer.util.loadModel(path)` | `vtkMRMLModelNode` |
| Markups (`.mrk.json`) | `slicer.util.loadMarkups(path)` | e.g. `vtkMRMLMarkupsFiducialNode` |
| Segmentation | `slicer.util.loadSegmentation(path)` | `vtkMRMLSegmentationNode` |

These do NOT exist: `slicer.io`, `slicer.core`, `slicer.vtk`, `slicer.util.loadVolumeFromFile`, `slicer.util.loadData`, `slicer.util.loadMarkupFromFile`, `slicer.util.loadMarkupFromJSON`, `slicer.util.loadMarkupsFiducialList`, `slicer.util.setNodeName`, `vtk.vtkMRMLModelNode`.

Don't create an empty node with `slicer.vtkMRMLModelNode()` or `AddNewNodeByClass` for a file. It will have no data. `loadVolume` cannot read mesh files such as STL. Don't parse the file yourself with `open()` or `json`.

```python
node = slicer.util.loadModel(path)
node.SetName('MyModel')
print(node.GetID(), node.GetClassName(), node.GetName(), node.GetPolyData().GetNumberOfPoints())
```

For a volume, print `node.GetImageData().GetDimensions()`. For markups, print `node.GetNumberOfControlPoints()`. If the loader raises an error, read the message and fix the path before trying anything else.
