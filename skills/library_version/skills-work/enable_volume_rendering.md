---
description: Use when the user wants a volume shown with volume rendering in the 3D view
category: view
sources: 33
---
Use `slicer.modules.volumerendering.logic()` as is, without importing anything: `import slicer.modules.volumerendering` and `from slicer.modules.volumerendering import logic` both fail. `CreateDefaultVolumeRenderingNodes(volumeNode)` returns one display node, not a list, so don't index it. Make it visible with `SetVisibility(True)`. Reset the camera on `lm.threeDWidget(0).threeDView()`, since the widget itself has no `resetCamera`.

These do NOT exist: `volumeNode.EnableVolumeRendering()`, `slicer.util.enableVolumeRendering`, `vrLogic.EnableVolumeRendering`, `vrLogic.SetVolumeToRender`, `view.GetVolumes()`, `view.GetRenderers()`, `view.fit()`, `lm.threeDView(0)`, `lm.threeDWidgets()`, `slicer.vtk`. The 3D view has no slice logic and no composite node.

Load in a first script, then do the rendering in a second one:

```python
# script 1: only put the nodes in the scene
vol = slicer.util.loadVolume(r'C:\data\file.nrrd')
vol.SetName('MyVolume')
print('LOADED', vol.GetName(), vol.GetID())
```

```python
# script 2: send after the LOADED line; after an error fix and resend only this script
vol = slicer.util.getNode('MyVolume')
vrLogic = slicer.modules.volumerendering.logic()
dn = vrLogic.CreateDefaultVolumeRenderingNodes(vol)
dn.SetVisibility(True)
v = slicer.app.layoutManager().threeDWidget(0).threeDView()
v.resetFocalPoint()
v.resetCamera()
print(vol.GetName(), dn.GetClassName(), dn.GetVisibility(),
      [n.GetName() for n in slicer.util.getNodesByClass('vtkMRMLScalarVolumeNode')])
```

Before replying, check the printout: the display node class name contains `VolumeRendering`, its visibility is 1, and the volume appears only once. You cannot see the rendered image, so don't describe what it looks like.
