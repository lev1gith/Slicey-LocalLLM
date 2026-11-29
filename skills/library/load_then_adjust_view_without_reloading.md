---
description: Use for any request that loads a file and then changes how it is displayed, so that a failed display step never loads the file a second time
category: view
sources: 27, 28, 32, 33
---
Use two separate scripts. Script 1 loads the file once with the right loader, names the node with `SetName`, and prints its ID. Script 2 fetches the node with `slicer.util.getNode('MyVolume')` and changes the display. If script 2 fails, fix and rerun only script 2. Rerunning the loader adds another copy of the data each time.

- Loaders: `slicer.util.loadVolume(path)`, `slicer.util.loadModel(path)`. These do NOT exist: `slicer.util.loadFile`, `slicer.util.addVolume`, `slicer.io`, `SlicerCore`, `slicer.nrrd`, `slicer.mixins`.
- A loader's second argument is a properties dict such as `{'name': 'MyVolume'}`, not a plain string. For `slicer.util.loadNodeFromFile` the second argument is the file type, so passing a name there breaks the load.
- Methods are CamelCase: `SetName`, not `setName`.

```python
# script 1
volumeNode = slicer.util.loadVolume(path)
volumeNode.SetName('MyVolume')
print(volumeNode.GetID(), volumeNode.GetClassName())
```

```python
# script 2 (and any retry)
volumeNode = slicer.util.getNode('MyVolume')
# ... display changes ...
vols = slicer.util.getNodesByClass('vtkMRMLScalarVolumeNode')
print([(n.GetName(), n.GetID()) for n in vols])
```

If the listing shows leftover copies from earlier attempts, delete them with `slicer.mrmlScene.RemoveNode(node)`. The user usually expects exactly one node with the requested name, and the views should point at that node.
