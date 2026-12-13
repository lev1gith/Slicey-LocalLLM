---
description: Use when the user wants a volume displayed with volume rendering in the 3D view
category: view
sources: 33
---
Use the Volume Rendering module logic. `CreateDefaultVolumeRenderingNodes(volumeNode)` creates and returns the volume rendering display node. Call `SetVisibility(True)` on it, then reset the 3D camera so the volume is framed. The 3D view is `lm.threeDWidget(0).threeDView()`; `threeDWidget` needs the index `0`.

These do NOT exist: `volumeNode.enableVolumeRendering()`, `volumeNode.SetVolumeRendererVisibility`, `slicer.moduleManager()`, `slicer.io`, `slicer.vtk`, `slicer.vtkRenderNode`, `slicer.util.updateVolumeRendering`, `slicer.app.modalWindow()`, `slicer.app.currentMainWindow()`, `lm.threeDWidgets()`, `lm.threeDWidgetForCurrentActiveView()`, `mrmlScene.defaultThreeDRenderingNode()`. `loadVolume` already adds the node to the scene, so don't call `slicer.mrmlScene.AddNode` on it.

```python
vol = slicer.util.getNode('MyVolume')   # load once beforehand with slicer.util.loadVolume(path)
vrLogic = slicer.modules.volumerendering.logic()
dn = vrLogic.CreateDefaultVolumeRenderingNodes(vol)
dn.SetVisibility(True)
lm = slicer.app.layoutManager()
v = lm.threeDWidget(0).threeDView()
v.resetFocalPoint()
v.resetCamera()
print(vol.GetName(), dn.GetClassName(), dn.GetVisibility(), lm.threeDViewCount,
      len(slicer.util.getNodesByClass('vtkMRMLScalarVolumeNode')))
```

Before replying, confirm the display node class name contains `VolumeRendering`, its visibility is 1, and the scene holds only one copy of the volume. You have not seen the rendered image, so don't describe how it looks.
