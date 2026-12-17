---
description: Use when a request loads a file and then changes how it is displayed, so that rerunning the script after an error never loads the data twice
category: view
sources: 27, 28, 32, 33
---
A loader runs every time its script runs, and each run adds another copy of the data. So look up the node by name first, and load only when it is missing. A script written this way is safe to rerun.

Load, rename and change the display in one script, because variables do not survive between calls. If the script fails, fix the error and rerun the whole guarded script.

- Loaders: `slicer.util.loadVolume(path)` and `slicer.util.loadModel(path)`. These do NOT exist: `slicer.util.loadFile`, `slicer.util.addVolume`, `slicer.io`, `SlicerCore`.
- An optional second argument is a properties dict such as `{'name': 'MyVolume'}`, never a plain string.
- Node methods are CamelCase: `SetName`, not `setName`.

```python
found = [n for n in slicer.util.getNodesByClass('vtkMRMLScalarVolumeNode') if n.GetName() == 'MyVolume']
volumeNode = found[0] if found else slicer.util.loadVolume(path)
volumeNode.SetName('MyVolume')
# ... display changes ...
print([(n.GetName(), n.GetID()) for n in slicer.util.getNodesByClass('vtkMRMLScalarVolumeNode')])
```

For models, use class `vtkMRMLModelNode` and `loadModel`. If the printed list shows duplicates, remove the extras with `slicer.mrmlScene.RemoveNode(node)`. The user normally wants exactly one node with the requested name, and the views should show that node.
