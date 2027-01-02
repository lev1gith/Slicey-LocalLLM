---
description: Use when the user wants some or all segments of a segmentation exported or converted into a label map volume node in the scene; also only chosen segments, only one segment to a label map that has exactly the geometry of a reference volume (a coarser volume with larger voxels too), with chosen label values (a color table that has these names at these indices), or saved together with its color table file (.ctbl)
category: export
sources: esc-0011, 336, 337, 341, 346
---
Don't build the label map volume yourself: the segmentations module logic fills an empty `vtkMRMLLabelMapVolumeNode` and sets its voxels, spacing, origin and directions. The segmentation stays unchanged.

Load the files in a first script of its own that prints a `LOADED` line (the segmentation, and the reference volume if one is named). Then send this script once. Change only the names and the five settings at the top; keep every other line.

```python
# script 2: send after the LOADED line; after an error fix and resend only this script
import vtk, numpy as np
segment_names = None             # None: all segments. Or only some: ['MySegmentA', 'MySegmentB']
reference_volume_name = None     # None, or the name of the loaded volume whose geometry (size, spacing, position) the label map must have
label_values = 'CHOOSE'          # replace CHOOSE: the label values the user asked for, {'MySegmentA': 10, 'MySegmentB': 20}; None (no quotes) ONLY when the user names no label values (then 1, 2, 3 in order)
labelmap_file = None             # None, or the file to save the label map to, r'C:\data\out\labels.nrrd'
color_table_file = None          # None, or the file to save the color table (label value and name of each segment) to, r'C:\data\out\colors.ctbl'
seg = slicer.util.getNode('MySegmentation')
s = seg.GetSegmentation()
if segment_names is None:
    segment_names = [s.GetSegment(i).GetName() for i in s.GetSegmentIDs()]
ids = vtk.vtkStringArray()
for name in segment_names:
    ids.InsertNextValue(s.GetSegmentIdBySegmentName(name))
reference = slicer.util.getNode(reference_volume_name) if reference_volume_name else None
colors = None
if label_values:
    colors = slicer.mrmlScene.AddNewNodeByClass('vtkMRMLColorTableNode', 'MyLabelmap Colors')
    colors.SetTypeToUser()
    colors.SetNumberOfColors(max(label_values.values()) + 1)
    colors.SetNamesInitialised(True)
    for index in range(colors.GetNumberOfColors()):
        colors.SetColor(index, 'unused ' + str(index), 0.0, 0.0, 0.0, 0.0)
    for name, value in label_values.items():
        r, g, b = s.GetSegment(s.GetSegmentIdBySegmentName(name)).GetColor()
        colors.SetColor(value, name, r, g, b, 1.0)
lab = slicer.mrmlScene.AddNewNodeByClass('vtkMRMLLabelMapVolumeNode', 'MyLabelmap')
ok = slicer.modules.segmentations.logic().ExportSegmentsToLabelmapNode(seg, ids, lab, reference, slicer.vtkSegmentation.EXTENT_REFERENCE_GEOMETRY, colors)
table = lab.GetDisplayNode().GetColorNode()
a = slicer.util.arrayFromVolume(lab)
values = [int(v) for v in np.unique(a) if v != 0]
print('DONE', ok, lab.GetName(), lab.GetClassName(), 'size', a.shape[::-1], 'spacing', lab.GetSpacing(), 'labels (value, name, voxels):', [(v, table.GetColorName(v), int((a == v).sum())) for v in values])
if labelmap_file:
    print('SAVED', slicer.util.saveNode(lab, labelmap_file), labelmap_file)
if color_table_file:
    print('SAVED', slicer.util.saveNode(table, color_table_file), color_table_file)
```

| Request | settings |
|---|---|
| only two of the segments, with the geometry of the volume `MyVolume` | `segment_names = ['MySegmentB', 'MySegmentC']`, `reference_volume_name = 'MyVolume'` |
| the first segment gets label value 10, the next 20, the last 30 | `label_values = {'MySegmentA': 10, 'MySegmentB': 20, 'MySegmentC': 30}` |
| save the label map and its color table | `labelmap_file = r'...\labels.nrrd'`, `color_table_file = r'...\colors.ctbl'` |

When the `DONE` line shows `True` and the labels with more than zero voxels (and a `SAVED True` line for each file asked for), the task is finished: reply with the printed values. Do not run the script again; it would add a second label map.

- Export several segments with **one** call: all their IDs go into the one `ids` array, a `vtk.vtkStringArray` of segment **IDs** (not a Python list, not names). A second export call into the same label map node replaces what the first one wrote.
- These do NOT exist or don't work: `labelNode.SetDimensions`, `labelNode.SetImageSpacing`, `labelNode.SetBinaryLabelmap`, `segNode.GetReferenceImageGeometryParameterFromVolumeNode`, `segNode.GetReferenceImageNode`, `vtk.vtkOrientedImageData`, `slicer.util.exportSegmentToLabelmap`.
