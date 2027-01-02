---
description: Use when the user wants a copy, duplicate or clone of a volume, or a new volume computed from the voxels of another one (clip, cap, set values below or above a limit, scale, add, subtract, mask)
category: process
sources: 70, 71
---
A copy is a second node with its own voxels, so afterwards the scene has **two** volumes. Loading the file under the copy's name gives only one volume and is not a copy; `SetName` never copies. Script 1 loads the file under its own name (for example the file name), script 2 makes the copy and gives it the name the user asked for. Make the copy with `CloneVolume`; it keeps the geometry (spacing, origin, directions) and returns the new node.

```python
# plain copy. script 2: send after the LOADED line of the loading script
vol = slicer.util.getNode('MyVolume')
out = slicer.modules.volumes.logic().CloneVolume(slicer.mrmlScene, vol, 'MyVolume Copy')
print('DONE', out.GetName(), out.GetID(), 'copy of', vol.GetName(), vol.GetID())
```

For a plain copy that is all: never change the copy's voxels unless the user asks for it.

To compute a new volume, clone the same way and then change the clone's voxel array in place. The original stays untouched. A node made with `AddNewNodeByClass('vtkMRMLScalarVolumeNode')` plus `updateVolumeFromArray` loses the geometry, so don't build the result that way.

```python
# new volume from voxel math. script 2: send after the LOADED line of the loading script
import numpy as np
vol = slicer.util.getNode('MyVolume')
out = slicer.modules.volumes.logic().CloneVolume(slicer.mrmlScene, vol, 'MyVolume Result')
arr = slicer.util.arrayFromVolume(out)   # the clone's own voxels
arr[arr > 500] = 500                      # example: cap at 500; the condition and value come from the request
slicer.util.arrayFromVolumeModified(out)
print('DONE', out.GetName(), arr.shape, arr.min(), arr.max(), 'original', slicer.util.arrayFromVolume(vol).min(), slicer.util.arrayFromVolume(vol).max())
```

When `DONE` is printed the task is finished: there are two volumes, the original under its own name and the new one. Reply; do not clone again.

These do NOT exist: `slicer.util.cloneVolume`, `slicer.util.copyNode`, `vol.Clone()`, `vol.Copy()` for making a second node, `slicer.util.addVolumeNode`.
