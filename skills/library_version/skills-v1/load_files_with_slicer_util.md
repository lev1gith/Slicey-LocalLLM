---
description: Use when the user wants a volume, label map, model, markups or segmentation file loaded into the scene, possibly with a chosen node name
category: load
sources: 01, 05, 06
---
Use the `slicer.util` loader that matches the data type. Each loader returns the new node. Keep that return value, rename the node with `SetName` if the user gave a name, and print a short check.

| Data | Call | Node class |
|---|---|---|
| Image volume (NRRD, NIfTI, MHA...) | `slicer.util.loadVolume(path)` | `vtkMRMLScalarVolumeNode` |
| Label map | `slicer.util.loadLabelVolume(path)` | `vtkMRMLLabelMapVolumeNode` |
| Surface model (STL, OBJ, VTK, PLY) | `slicer.util.loadModel(path)` | `vtkMRMLModelNode` |
| Markups JSON (points, lines, curves) | `slicer.util.loadMarkups(path)` | e.g. `vtkMRMLMarkupsFiducialNode` |
| Segmentation | `slicer.util.loadSegmentation(path)` | `vtkMRMLSegmentationNode` |

These do NOT exist, so never call them: `slicer.io`, `slicer.core`, `slicer.vtk`, `SlicerIO`, `slicer.mrVolumeModel`, `slicer.util.loadVolumeFromFile`, `slicer.util.loadData`, `slicer.util.createVolumeFromNrrd`, `slicer.util.loadMarkupFromFile`, `slicer.util.loadMarkupsFiducialList`, `slicer.util.setNodeName`. Don't build nodes by hand with raw VTK readers. One loader call is enough.

Rename with the method `node.SetName(...)`, with a capital S. Slicer and VTK methods use CamelCase.

```python
volumeNode = slicer.util.loadVolume(path)
volumeNode.SetName("MyVolume")
print(volumeNode.GetID(), volumeNode.GetClassName(), volumeNode.GetName(),
      volumeNode.GetImageData().GetDimensions())
```

To check a model, print `modelNode.GetPolyData().GetNumberOfPoints()`. To check markups, print `markupsNode.GetNumberOfControlPoints()`. If the loader raises an error, read the message and fix the path before you try anything else.
