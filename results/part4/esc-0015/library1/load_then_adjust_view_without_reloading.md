---
description: Use when a request loads a volume or model file and then changes its display (color map, window/level, showing it in the slice views), so the script can be rerun after an error without loading the data twice
category: view
sources: 27, 28, 32, 33, esc-0007
---
Every call to a loader adds a new copy of the data to the scene. Look up the node by name first and load only if it is missing. A script written this way is safe to rerun.

Do the loading, renaming and display changes in one script, because variables do not carry over between calls. If the script fails, fix the error and rerun the whole guarded script.

- Loaders: `slicer.util.loadVolume(path)` and `slicer.util.loadModel(path)`. These do NOT exist: `slicer.util.loadFile`, `slicer.util.addVolume`, `slicer.io`, `SlicerCore`.
- The optional second argument is a properties dict such as `{'name': 'MyVolume'}`, never a plain string.
- Node methods use CamelCase: `SetName`, not `setName`.

**Color map.** Each color map is a color node that already exists in the scene, with the same name shown in the Volumes module (for example `Grey`, `Rainbow`, `Ocean`). Find it by name in `slicer.util.getNodesByClass('vtkMRMLColorNode')`. Attach it with `d.SetAndObserveColorNodeID(colorNode.GetID())`, where `d = volumeNode.GetDisplayNode()`. Read it back with `d.GetColorNode().GetName()`. If the name is not found, print the color node names once and use the exact match. These do NOT work: `lut.SetColorMapName`, `d.SetDefaultColorMap(...)`, `vol.GetVolumeNodeProperties()`, `from vtk import vtkMRMLColorNode` (any `from vtk import vtkMRML...` fails).

**Window/level.** Call `d.SetAutoWindowLevel(False)`, then `d.SetWindowLevel(window, level)`. Read back with `d.GetWindow()` and `d.GetLevel()`.

```python
found = [n for n in slicer.util.getNodesByClass('vtkMRMLScalarVolumeNode') if n.GetName() == 'MyVolume']
volumeNode = found[0] if found else slicer.util.loadVolume(path)
volumeNode.SetName('MyVolume')
d = volumeNode.GetDisplayNode()
colors = [c for c in slicer.util.getNodesByClass('vtkMRMLColorNode') if c.GetName() == 'Rainbow']
if colors:
    d.SetAndObserveColorNodeID(colors[0].GetID())
else:
    print(sorted(c.GetName() for c in slicer.util.getNodesByClass('vtkMRMLColorNode'))[:80])
slicer.util.setSliceViewerLayers(background=volumeNode, fit=True)
print(d.GetColorNode().GetName(), d.GetWindow(), d.GetLevel())
print([(n.GetName(), n.GetID()) for n in slicer.util.getNodesByClass('vtkMRMLScalarVolumeNode')])
```

For models, use the class `vtkMRMLModelNode` and `loadModel`. If the printed node list shows duplicates, delete the extras with `slicer.mrmlScene.RemoveNode(node)`.

Before replying, make sure that:
- the printed color node name is the one the user asked for;
- exactly one node has the requested name;
- the slice views show that node.
