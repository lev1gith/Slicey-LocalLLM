---
description: Use when the user wants a volume shown in one or more slice views (Red, Yellow, Green) wants a label map or second volume overlaid with an opacity, a slice view's orientation or slice position (offset in mm) changed, or a volume's display window and level set
category: view
sources: 27, 28
---
Load in a first script. In the second script get the volume by name and loop over the views. Get each view with `lm = slicer.app.layoutManager()` and `w = lm.sliceWidget(name)`, where `name` is `'Red'`, `'Yellow'` or `'Green'`.

- The volume shown is set on the slice composite node: `w.sliceLogic().GetSliceCompositeNode().SetBackgroundVolumeID(volumeNode.GetID())`.
- The orientation is set on the slice node: `w.mrmlSliceNode().SetOrientation('Axial')`, `'Sagittal'` or `'Coronal'`, using the word the user chose.
- Finish each view with `w.sliceLogic().FitSliceToAll()`.
- A label map goes on the label layer: `comp.SetLabelVolumeID(labelNode.GetID())` and `comp.SetLabelOpacity(0.5)`. A second volume goes on the foreground layer: `comp.SetForegroundVolumeID(...)` and `comp.SetForegroundOpacity(0.5)`.
- Slice position in mm: `w.sliceLogic().SetSliceOffset(12.5)` after fitting; read it back with `GetSliceOffset()`.
- Window/level belongs to the volume, not the view: `d = volumeNode.GetDisplayNode()`, `d.SetAutoWindowLevel(False)`, `d.SetWindowLevel(window, level)`; read back `d.GetWindow()`, `d.GetLevel()`.

These do NOT exist: `volumeNode.sliceLogic()`, `lm.sliceLogic()`, `from slicer import layoutManager`, `slicer.util.getSliceWidget`, `slicer.util.setBackgroundVolume`, `lm.sliceWidgets()`, `widget.setBackgroundVolume`, `setSliceOrientation`. The three slice views always exist, so never create slice view nodes.

```python
# script 1: only put the nodes in the scene
volumeNode = slicer.util.loadVolume(r'C:\data\file.nrrd')
volumeNode.SetName('MyVolume')
print('LOADED', volumeNode.GetName(), volumeNode.GetID())
```

```python
# script 2: send after the LOADED line; after an error fix and resend only this script
volumeNode = slicer.util.getNode('MyVolume')
lm = slicer.app.layoutManager()
res = {}
for name in ['Red', 'Yellow', 'Green']:   # only the views the user named
    w = lm.sliceWidget(name)
    comp = w.sliceLogic().GetSliceCompositeNode()
    comp.SetBackgroundVolumeID(volumeNode.GetID())
    # w.mrmlSliceNode().SetOrientation('Coronal')   # only if requested
    w.sliceLogic().FitSliceToAll()
    # comp.SetLabelVolumeID(labelNode.GetID()); comp.SetLabelOpacity(0.5)   # only if requested
    # w.sliceLogic().SetSliceOffset(12.5)   # only if requested
    res[name] = (comp.GetBackgroundVolumeID(), w.mrmlSliceNode().GetOrientation(), comp.GetLabelOpacity(), w.sliceLogic().GetSliceOffset())
print(volumeNode.GetID(), res, [n.GetName() for n in slicer.util.getNodesByClass('vtkMRMLScalarVolumeNode')])
```

Touch only the views the user mentioned. Before replying, read the printout: each changed view should have the volume's ID as background and the requested orientation, and there should be exactly one volume with the requested name.
