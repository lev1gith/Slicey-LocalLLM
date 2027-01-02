---
description: Use when the user wants a transform that is loaded from a file (.h5, .tfm) applied to a segmentation, a volume (CT), a model or a point list: the data nodes moved with the loaded transform, put under it, and hardened so that the move is permanent on each of them
category: transform
sources: 276, 280
---
Two scripts. Script 1 only loads; the transform file is loaded with `slicer.util.loadTransform(path)`:

```python
# script 1: only load (use the loader that fits each file: loadSegmentation, loadVolume, loadModel, loadMarkups)
t = slicer.util.loadTransform(r'C:\data\my_transform.h5')
seg = slicer.util.loadSegmentation(r'C:\data\my.seg.nrrd')
seg.SetName('MySegmentation')
print('LOADED', t.GetName(), t.GetClassName(), seg.GetName(), seg.GetClassName())
```

```python
# script 2: send once, after the LOADED line; t is the transform loaded in script 1
move_names = ['MySegmentation']         # the name of every node that the transform moves
harden = True                           # True = harden (permanent); False = the node only stays under the transform
for name in move_names:
    node = slicer.util.getNode(name)
    node.SetAndObserveTransformNodeID(t.GetID())     # apply the transform
    if harden:
        node.HardenTransform()
    parent = node.GetParentTransformNode()
    print('DONE', name, 'under', parent.GetName() if parent else 'no transform (hardened)')
```

When a `DONE` line is printed for every node the task is finished: reply. Never send script 2 a second time and never call `SetAndObserveTransformNodeID` or `HardenTransform` again on a hardened node: it would be moved twice. No new transform node is created.

These do NOT exist: `slicer.modules.segmentations.logic().ApplyTransform`, `node.ApplyTransform(t)` with a transform node, `node.SetTransformNode`, `slicer.util.applyTransform`, `slicer.util.hardenTransform`.
