---
description: Use when the user wants the segment list of a segmentation cleaned up or edited: remove (delete) named segments, rename segments, rename by size (the one with the larger volume becomes Large, the other Small), reorder segments (reverse the order, move a segment to the top of the list), hide a segment for now without deleting it, and save (export) the loaded or edited segmentation as a .seg.nrrd file
category: segment
sources: 37, 76, 328, 329, 333, 344
---
Load the segmentation in a first script of its own. Then send script 2 once. Change only the names and the six settings at the top; keep every other line.

```python
# script 1: only load (a label map file loaded "as a segmentation" also uses loadSegmentation)
seg = slicer.util.loadSegmentation(r'C:\data\my.seg.nrrd')
seg.SetName('MySegmentation')      # if the user gives no name, keep this line as it is
print('LOADED', seg.GetName(), seg.GetID(), [seg.GetSegmentation().GetSegment(i).GetName() for i in seg.GetSegmentation().GetSegmentIDs()])
```

```python
# script 2: send after the LOADED line; after an error fix and resend only this script
remove_names = []              # segments to delete, for example ['Air', 'Soft Tissue']
rename = {}                    # old name: new name, for example {'Metal': 'Implant'}
names_by_size = []             # ['Large', 'Small']: the segment with the most voxels gets the first name, the next one the second name
hide_names = []                # segments to hide in the views; they are not deleted, for example ['MySegment']
new_order = []                 # all segment names in the wanted order, for example ['MyThird', 'MySecond', 'MyFirst'] to reverse three segments
save_path = None               # None, or the file to save the segmentation to, r'C:\data\out\edited.seg.nrrd'
seg = slicer.util.getNode('MySegmentation')
s = seg.GetSegmentation()
for name in remove_names:
    sid = s.GetSegmentIdBySegmentName(name)
    if sid:
        s.RemoveSegment(sid)
for old_name, new_name in rename.items():
    sid = s.GetSegmentIdBySegmentName(old_name)
    if sid:
        s.GetSegment(sid).SetName(new_name)
if names_by_size:
    from vtk.util import numpy_support
    sizes = {}
    for sid in s.GetSegmentIDs():
        labelmap = slicer.vtkOrientedImageData()
        seg.GetBinaryLabelmapRepresentation(sid, labelmap)
        sizes[sid] = int((numpy_support.vtk_to_numpy(labelmap.GetPointData().GetScalars()) > 0).sum())     # voxel count
    for sid, new_name in zip(sorted(sizes, key=sizes.get, reverse=True), names_by_size):
        s.GetSegment(sid).SetName(new_name)
    print('SIZES', [(s.GetSegment(sid).GetName(), n) for sid, n in sizes.items()])
for name in hide_names:
    seg.GetDisplayNode().SetSegmentVisibility(s.GetSegmentIdBySegmentName(name), False)
for index, name in enumerate(new_order):
    s.SetSegmentIndex(s.GetSegmentIdBySegmentName(name), index)
if save_path:
    print('SAVED', slicer.util.saveNode(seg, save_path), save_path)
print('DONE segments now:', [s.GetSegment(i).GetName() for i in s.GetSegmentIDs()])
```

When the `DONE` line shows the wanted segment names in the wanted order the task is finished: reply with that list and send no further script. The voxels of the segments stay as they are.

All of these are methods of `s = seg.GetSegmentation()`, and a segment is addressed by its ID string, not by its name or index: `s.RemoveSegment(sid)`, `s.GetSegment(sid).SetName(name)`, `s.SetSegmentIndex(sid, index)`. These do NOT exist: `seg.RemoveSegment`, `s.RemoveSegmentByName`, `s.DeleteSegment`, `s.RenameSegment`, `s.ReorderSegments`, `s.MoveSegment`, `s.GetSegments()`.
