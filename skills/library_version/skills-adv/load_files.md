---
description: Use when the user wants a volume, label map, surface model (STL, OBJ, VTK file loaded as a model), markups or segmentation file loaded into the scene, optionally under a given node name, and possibly displayed or changed afterwards
category: load
sources: 01, 05, 06, 27, 28, 32, 33
---
Pick the `slicer.util` loader for the file type. It creates the node, fills it with the data and returns it. Give the returned node the requested name with `SetName`, and print a check.

| Data | Call | Node class |
|---|---|---|
| Image volume (NRRD, NIfTI, MHA...) | `slicer.util.loadVolume(r'C:\data\file.nrrd')` | `vtkMRMLScalarVolumeNode` |
| Label map | `slicer.util.loadLabelVolume(r'C:\data\file.nrrd')` | `vtkMRMLLabelMapVolumeNode` |
| Surface model (STL, OBJ, VTK, PLY) | `slicer.util.loadModel(r'C:\data\file.nrrd')` | `vtkMRMLModelNode` |
| Markups (`.mrk.json`) | `slicer.util.loadMarkups(r'C:\data\file.nrrd')` | e.g. `vtkMRMLMarkupsFiducialNode` |
| Segmentation | `slicer.util.loadSegmentation(r'C:\data\file.nrrd')` | `vtkMRMLSegmentationNode` |

An optional second argument is a properties dict such as `{'name': 'MyVolume'}`, never a plain string. `loadVolume` cannot read mesh files such as STL, or segmentation files.

These do NOT exist: `slicer.io`, `slicer.core`, `slicer.vtk`, `SlicerCore`, `slicer.util.loadFile`, `slicer.util.loadData`, `slicer.util.loadVolumeFromFile`, `slicer.util.addVolume`, `slicer.util.loadMarkupFromFile`, `slicer.util.loadMarkupFromJSON`, `slicer.util.loadMarkupsFiducialList`, `slicer.util.setNodeName`, `vtk.vtkMRMLModelNode`.

Don't create an empty node with `slicer.vtkMRMLModelNode()` or `AddNewNodeByClass` for a file; it will have no data. Don't parse the file yourself with `open()` or `json`.

Load in a script of its own that only loads, renames and prints. Put all files the user named into this one script:

```python
# script 1: only put the nodes in the scene
node = slicer.util.loadModel(r'C:\data\file.nrrd')
node.SetName('MyModel')
print('LOADED', node.GetName(), node.GetClassName(), node.GetID(), node.GetPolyData().GetNumberOfPoints())
```

When the result shows the `LOADED` line, loading is finished for good. If the user asked only for loading, reply now. Otherwise do the rest (display changes, measuring, saving) in a second script that starts with `node = slicer.util.getNode('MyModel')`. If the second script fails, fix it and send only that script again.

For a volume, print `node.GetImageData().GetDimensions()`. For markups, print `node.GetNumberOfControlPoints()`. Every scene already contains the slice-plane models, so look at the names in a model listing. If the loader raises an error, read the message and fix the path before trying anything else.

The user expects exactly one node per loaded file, so a file whose `LOADED` line you have seen is never loaded again.
