---
description: Use when the user wants a color legend (color bar, scalar bar) shown, hidden or limited to certain views for a volume or model, or wants any node displayed only in chosen slice or 3D views
category: view
sources: esc-0018
---
A color legend is a separate display node (`vtkMRMLColorLegendDisplayNode`) attached to a volume or model. Changing the color map with `SetAndObserveColorNodeID` does NOT create a legend, so leave the color map alone unless the user asks to change it.

- **Create:** `slicer.modules.colors.logic().AddDefaultColorLegendDisplayNode(node)` returns the legend. Pass the volume or model node itself, not its ID.
- **Show or hide:** `legend.SetVisibility(True)` or `legend.SetVisibility(False)`.
- **Limit to views:** `legend.SetViewNodeIDs([id1, id2])` takes a list of view node IDs. An empty list means all views. The same call works on other display nodes, such as `modelNode.GetDisplayNode()`.
- **Get view IDs:** for a slice view, `lm.sliceWidget(name).mrmlSliceNode().GetID()`. For the 3D view, `lm.threeDWidget(0).mrmlViewNode().GetID()`.

To limit a legend, set the views on the legend, not on the volume's display node. For a legend in a slice view, the volume must also be shown there, so set it as the background of that view.

Variables are lost between calls, so do everything in one script that is safe to rerun. This example shows a volume's legend in chosen slice views only:

```python
found = [n for n in slicer.util.getNodesByClass('vtkMRMLScalarVolumeNode') if n.GetName() == 'MyVolume']
volumeNode = found[0] if found else slicer.util.loadVolume(path)
volumeNode.SetName('MyVolume')
lm = slicer.app.layoutManager()
viewIds = []
for name in ['Yellow']:   # replace with the slice views the user named
    w = lm.sliceWidget(name)
    w.sliceLogic().GetSliceCompositeNode().SetBackgroundVolumeID(volumeNode.GetID())
    w.sliceLogic().FitSliceToAll()
    viewIds.append(w.mrmlSliceNode().GetID())
legend = slicer.modules.colors.logic().AddDefaultColorLegendDisplayNode(volumeNode)
legend.SetViewNodeIDs(viewIds)   # skip this line to show it in all views
legend.SetVisibility(True)       # False to hide it
print(legend.GetClassName(), legend.GetVisibility())
print([legend.GetNthViewNodeID(i) for i in range(legend.GetNumberOfViewNodeIDs())])
print(len(slicer.util.getNodesByClass('vtkMRMLColorLegendDisplayNode')))
print([n.GetName() for n in slicer.util.getNodesByClass('vtkMRMLScalarVolumeNode')])
```

Before replying, read the printed output and confirm that:
- the class is `vtkMRMLColorLegendDisplayNode` and at least one such node exists; if there is none, the legend was not made
- visibility is 1 if the user wanted it shown, or 0 if they wanted it hidden
- the view IDs are exactly the views the user asked for (an empty list means all views)
- the volume is listed only once
