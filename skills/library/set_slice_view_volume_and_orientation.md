---
description: Use when the user wants a volume shown in one or more slice views (Red, Yellow, Green), wants a slice view's orientation changed, or wants a slice view moved to a slice offset in mm
category: view
sources: 27, 28, esc-0021
---
Do everything in one script. Load the volume once with a guarded load, then loop over the views the user named. Get a view with `lm = slicer.app.layoutManager()` and `w = lm.sliceWidget(name)`, where `name` is `'Red'`, `'Yellow'` or `'Green'`.

- **Volume:** set it on the slice composite node with `w.sliceLogic().GetSliceCompositeNode().SetBackgroundVolumeID(volumeNode.GetID())`.
- **Orientation:** set it on the slice node with `w.mrmlSliceNode().SetOrientation('Axial')`. The other values are `'Sagittal'` and `'Coronal'`. Use the one the user asked for.
- **Fit:** call `w.sliceLogic().FitSliceToAll()` after you set the volume and orientation.
- **Offset (mm):** use `w.sliceLogic().SetSliceOffset(value)` and read it back with `w.sliceLogic().GetSliceOffset()`. The offset runs along the view's normal: Axial is S/I, Sagittal is R/L, Coronal is A/P. Fitting resets the offset, so set the offset after `FitSliceToAll()` and never fit again afterwards.

These do NOT exist: `sliceNode.SetAndObserveTransformNodeID` (do not move a view with a transform), `volumeNode.sliceLogic()`, `lm.sliceLogic()`, `from slicer import layoutManager`, `slicer.util.getSliceWidget`, `slicer.util.setBackgroundVolume`, `lm.sliceWidgets()`, `widget.setBackgroundVolume`, `setSliceOrientation`. The three slice views always exist. Never create slice view nodes.

```python
found = [n for n in slicer.util.getNodesByClass('vtkMRMLScalarVolumeNode') if n.GetName() == 'MyVolume']
volumeNode = found[0] if found else slicer.util.loadVolume(path)
volumeNode.SetName('MyVolume')
lm = slicer.app.layoutManager()
res = {}
for name in ['Yellow']:   # only the views the user named
    w = lm.sliceWidget(name)
    logic = w.sliceLogic()
    comp = logic.GetSliceCompositeNode()
    comp.SetBackgroundVolumeID(volumeNode.GetID())
    sn = w.mrmlSliceNode()
    # sn.SetOrientation('Axial')   # only if requested
    logic.FitSliceToAll()
    # logic.SetSliceOffset(offsetMm)   # only if requested; always after the fit
    res[name] = (comp.GetBackgroundVolumeID(), sn.GetOrientation(), logic.GetSliceOffset())
slicer.app.processEvents()
print(volumeNode.GetID(), res, [n.GetName() for n in slicer.util.getNodesByClass('vtkMRMLScalarVolumeNode')])
```

Change only the views the user mentioned. Before replying, read the printout. Each changed view should show the volume's ID as background and the requested orientation. If the user gave an offset, it should show that offset too. The user usually expects exactly one volume with the requested name.
