---
description: Use when the user wants a volume shown in one or more slice views (Red, Yellow, Green) or wants a slice view's orientation changed
category: view
sources: 27, 28
---
Use one script. Get the volume with a guarded load once, then loop over the views. Get each view with `lm = slicer.app.layoutManager()` and `w = lm.sliceWidget(name)`, where `name` is `'Red'`, `'Yellow'` or `'Green'`.

- The volume shown is set on the slice composite node: `w.sliceLogic().GetSliceCompositeNode().SetBackgroundVolumeID(volumeNode.GetID())`.
- The orientation is set on the slice node: `w.mrmlSliceNode().SetOrientation('Axial')`, `'Sagittal'` or `'Coronal'`, using the word the user chose.
- Finish each view with `w.sliceLogic().FitSliceToAll()`.

These do NOT exist: `volumeNode.sliceLogic()`, `lm.sliceLogic()`, `from slicer import layoutManager`, `slicer.util.getSliceWidget`, `slicer.util.setBackgroundVolume`, `lm.sliceWidgets()`, `widget.setBackgroundVolume`, `setSliceOrientation`. The three slice views always exist, so never create slice view nodes.

```python
found = [n for n in slicer.util.getNodesByClass('vtkMRMLScalarVolumeNode') if n.GetName() == 'MyVolume']
volumeNode = found[0] if found else slicer.util.loadVolume(path)
volumeNode.SetName('MyVolume')
lm = slicer.app.layoutManager()
res = {}
for name in ['Red', 'Yellow', 'Green']:   # only the views the user named
    w = lm.sliceWidget(name)
    comp = w.sliceLogic().GetSliceCompositeNode()
    comp.SetBackgroundVolumeID(volumeNode.GetID())
    # w.mrmlSliceNode().SetOrientation('Coronal')   # only if requested
    w.sliceLogic().FitSliceToAll()
    res[name] = (comp.GetBackgroundVolumeID(), w.mrmlSliceNode().GetOrientation())
print(volumeNode.GetID(), res, [n.GetName() for n in slicer.util.getNodesByClass('vtkMRMLScalarVolumeNode')])
```

Touch only the views the user mentioned. Before replying, read the printout: each changed view should have the volume's ID as background and the requested orientation, and there should be exactly one volume with the requested name.
