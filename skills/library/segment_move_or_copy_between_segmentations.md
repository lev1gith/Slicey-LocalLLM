---
description: Use when the user wants segments moved or copied from one segmentation node into another segmentation: move a segment into another segmentation (afterwards the first no longer holds it), or collect copies of all segments from two segmentations in a third, new segmentation (merge segmentations, the loaded ones keep their segments)
category: segment
sources: 330, 334
---
Load every segmentation file in a first script of its own, one `loadSegmentation` and one `SetName` per file, and print a `LOADED` line. A label map file loaded "as a segmentation" also uses `slicer.util.loadSegmentation`. Then send script 2 once; change only the names and the settings at the top.

```python
# script 1: only put the nodes in the scene
first = slicer.util.loadSegmentation(r'C:\data\first.seg.nrrd')
first.SetName('MyFirstSegmentation')
second = slicer.util.loadSegmentation(r'C:\data\second.nrrd')
second.SetName('MySecondSegmentation')
print('LOADED', first.GetName(), second.GetName())
```

```python
# script 2: send after the LOADED line; after an error fix and resend only this script
sources = [('MyFirstSegmentation', ['MySegment'])]     # (segmentation name, segment names); None instead of the list takes all its segments. Several sources: [('MyFirstSegmentation', None), ('MySecondSegmentation', None)]
target_name = 'MySecondSegmentation'                   # the segmentation that receives the segments; it is created if no segmentation has this name yet
move = True                                            # True: move (the segment is removed from its source). False: copy (the sources keep their segments)
found = [n for n in slicer.util.getNodesByClass('vtkMRMLSegmentationNode') if n.GetName() == target_name]
if found:
    target = found[0]
else:
    target = slicer.mrmlScene.AddNewNodeByClass('vtkMRMLSegmentationNode', target_name)
    target.CreateDefaultDisplayNodes()
t = target.GetSegmentation()
for source_name, segment_names in sources:
    src = slicer.util.getNode(source_name).GetSegmentation()
    if segment_names is None:
        segment_names = [src.GetSegment(i).GetName() for i in src.GetSegmentIDs()]
    for name in segment_names:
        sid = src.GetSegmentIdBySegmentName(name)
        if sid and not t.GetSegmentIdBySegmentName(name):
            print('copied' if not move else 'moved', name, t.CopySegmentFromSegmentation(src, sid, move))
for node in slicer.util.getNodesByClass('vtkMRMLSegmentationNode'):
    g = node.GetSegmentation()
    print('DONE', node.GetName(), [g.GetSegment(i).GetName() for i in g.GetSegmentIDs()])
```

| Request | settings |
|---|---|
| move segment `B` from `MyFirstSegmentation` into `MySecondSegmentation` | `sources = [('MyFirstSegmentation', ['B'])]`, `target_name = 'MySecondSegmentation'`, `move = True` |
| new segmentation `MyMerged` with copies of all segments of both | `sources = [('MyFirstSegmentation', None), ('MySecondSegmentation', None)]`, `target_name = 'MyMerged'`, `move = False` |

When the `DONE` lines show every segmentation with the wanted segments the task is finished: reply with these lists and do not run the script again. Never load a file a second time.

`CopySegmentFromSegmentation(sourceSegmentation, segmentId, removeFromSource)` is a method of the target's `GetSegmentation()`. These do NOT exist: `seg.MoveSegment`, `s.MoveSegmentTo`, `s.CopySegment`, `slicer.modules.segmentations.logic().MoveSegment`.
