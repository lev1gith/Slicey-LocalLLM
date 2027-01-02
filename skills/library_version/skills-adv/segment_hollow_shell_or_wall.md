---
description: Use when the user wants the Hollow effect: hollow a segment into a shell of some mm thickness, using the current segment as the inside surface, the outside surface or the medial surface (the shell extends to both sides of the old surface), or add a new segment that is a wall of some mm thickness enclosing a segment from the outside (hollow of a copy) while the segment itself stays unchanged
category: segment
sources: 316, 317
---
Load the segmentation in a first script of its own (`seg = slicer.util.loadSegmentation(path)`, `seg.SetName('MySegmentation')`, `print('LOADED', seg.GetName())`). Then send this script once. Change only the names and the four settings at the top; keep every other line.

```python
# script 2: send after the LOADED line; after an error fix and resend only this script
import numpy as np
segment_name = 'MySegment'
shell_mode = 'INSIDE_SURFACE'    # 'INSIDE_SURFACE': the segment is the inside, the shell (wall) lies around it. 'OUTSIDE_SURFACE': the shell lies inside the segment. 'MEDIAL_SURFACE': half of the thickness to each side of the surface
shell_thickness_mm = 2.0
new_segment_name = None          # None: hollow the segment itself. A name: the segment stays unchanged and the shell becomes a NEW segment (wall around it)
seg = slicer.util.getNode('MySegmentation')
s = seg.GetSegmentation()
source = s.GetSegmentIdBySegmentName(segment_name)
grid = slicer.mrmlScene.AddNewNodeByClass('vtkMRMLLabelMapVolumeNode', 'TempGrid')
slicer.modules.segmentations.logic().ExportAllSegmentsToLabelmapNode(seg, grid, slicer.vtkSegmentation.EXTENT_REFERENCE_GEOMETRY)
original = slicer.util.arrayFromSegmentBinaryLabelmap(seg, source, grid) > 0
target = source
if new_segment_name:
    target = s.GetSegmentIdBySegmentName(new_segment_name)
    if not target:
        target = s.AddEmptySegment('', new_segment_name)
    slicer.util.updateSegmentBinaryLabelmapFromArray(original.astype(np.uint8), seg, target, grid)
w = slicer.qMRMLSegmentEditorWidget()
w.setMRMLScene(slicer.mrmlScene)
en = slicer.mrmlScene.AddNewNodeByClass('vtkMRMLSegmentEditorNode')
en.SetOverwriteMode(en.OverwriteNone)        # the other segments stay unchanged
w.setMRMLSegmentEditorNode(en)
w.setSegmentationNode(seg)
w.setCurrentSegmentID(target)
w.setActiveEffectByName('Hollow')
e = w.activeEffect()
e.setParameter('ShellMode', shell_mode)
e.setParameter('ShellThicknessMm', str(shell_thickness_mm))
e.self().onApply()
w.setActiveEffect(None)
slicer.mrmlScene.RemoveNode(en)
counts = {s.GetSegment(i).GetName(): int(slicer.util.arrayFromSegmentBinaryLabelmap(seg, i, grid).sum()) for i in s.GetSegmentIDs()}
slicer.mrmlScene.RemoveNode(grid)
print('DONE hollow', shell_mode, shell_thickness_mm, 'mm; voxels per segment:', counts)
```

| Request | settings |
|---|---|
| hollow `A`, segment as medial surface, shell 4 mm | `segment_name = 'A'`, `shell_mode = 'MEDIAL_SURFACE'`, `shell_thickness_mm = 4.0` |
| new segment `A Wall`, a 2 mm wall enclosing `A` from the outside | `segment_name = 'A'`, `shell_mode = 'INSIDE_SURFACE'`, `shell_thickness_mm = 2.0`, `new_segment_name = 'A Wall'` |
| shell inside the old surface | `shell_mode = 'OUTSIDE_SURFACE'` |

When the `DONE` line is printed the task is finished: reply with the printed voxel counts and do not run the script again. The result may also show a `TypeError ... UnitAwareProperty` text from Slicer's own widgets: that is harmless.
