---
description: Use when the user wants a loaded volume shown in one or more slice views (Red, Yellow, Green), or wants a slice view's orientation changed
category: view
sources: 27, 28
---
Get each slice view's widget from the layout manager with `lm.sliceWidget(name)`. The view names are `'Red'`, `'Yellow'` and `'Green'`, and `lm.sliceViewNames()` lists them. Each widget gives you two nodes:

- The **slice composite node** (`sliceLogic().GetSliceCompositeNode()`) picks the volume. Call `SetBackgroundVolumeID(volumeNode.GetID())` on it.
- The **slice node** (`mrmlSliceNode()`) holds the orientation. Call `SetOrientation(name)` on it with a capitalized string such as `'Axial'`, `'Sagittal'` or `'Coronal'`, matching the user's word.

Then call `sliceLogic().FitSliceToAll()` so the whole volume fits in the view.

These do NOT exist: `slicer.util.getSliceWidget`, `slicer.util.getSliceViewByName`, `slicer.util.setBackgroundVolume`, `slicer.util.setMainSlice`, `slicer.util.createSliceViewNode`, `slicer.activeSliceViewer`, `slicer.app.activeSliceViews()`, `lm.sliceWidgets()`, `lm.sliceViews()`, `lm.sliceNodes()`, `widget.setBackgroundVolume`, `setSliceOrientation`, `slicer.mrml.Scene`. The three views already exist, so never create new slice view nodes.

```python
volumeNode = slicer.util.getNode('MyVolume')
lm = slicer.app.layoutManager()
res = {}
for name in ['Red', 'Yellow', 'Green']:   # or only the views the user named
    w = lm.sliceWidget(name)
    comp = w.sliceLogic().GetSliceCompositeNode()
    comp.SetBackgroundVolumeID(volumeNode.GetID())
    # w.mrmlSliceNode().SetOrientation('Coronal')   # only if an orientation was requested
    w.sliceLogic().FitSliceToAll()
    res[name] = (comp.GetBackgroundVolumeID(), w.mrmlSliceNode().GetOrientation())
print(volumeNode.GetID(), res)
```

Change only the views the user mentioned. Before replying, confirm from the printout that each changed view has the volume's ID as background and the requested orientation.
