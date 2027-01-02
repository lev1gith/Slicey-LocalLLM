---
description: Use when the user names a Segment Editor effect or wants a segment changed with one: Fill between slices (interpolate a segment drawn on a few slices), Hollow (shell), Smoothing by closing (fill holes), opening (remove thin bridges or spikes), median or Joint smoothing (smooth all segments at once with a smoothing factor), Islands (split islands into separate segments)
category: segment
sources: 152, 153, 156, 157, 167, 305, 306, 310
---
Run a Segment Editor effect from a script with a hidden editor widget. Load the files in a first script of its own, then send this script once and change only the names and the three effect lines:

```python
# script 2: send after the LOADED line
volume_name = None          # None, or the name of the loaded image; 'Fill between slices' needs it
seg = slicer.util.getNode('MySegmentation')
s = seg.GetSegmentation()
w = slicer.qMRMLSegmentEditorWidget()
w.setMRMLScene(slicer.mrmlScene)
en = slicer.mrmlScene.AddNewNodeByClass('vtkMRMLSegmentEditorNode')
en.SetOverwriteMode(slicer.vtkMRMLSegmentEditorNode.OverwriteNone)
w.setMRMLSegmentEditorNode(en)
w.setSegmentationNode(seg)
if volume_name:
    w.setSourceVolumeNode(slicer.util.getNode(volume_name))
w.setCurrentSegmentID(s.GetSegmentIdBySegmentName('MySegment'))
w.setActiveEffectByName('Smoothing')
e = w.activeEffect()
e.setParameter('SmoothingMethod', 'MORPHOLOGICAL_CLOSING')
e.setParameter('KernelSizeMm', '3')
e.self().onApply()
w.setActiveEffect(None)
slicer.mrmlScene.RemoveNode(en)
print('DONE effect applied, task finished')
```

The result may also show a `TypeError ... UnitAwareProperty` text from Slicer's own widgets: that is harmless and not an error of the script. After `DONE`, reply; do not check or measure the result with more scripts.

Every line up to `setCurrentSegmentID` is needed for every effect; the `SetOverwriteMode` line keeps the other segments unchanged. Effect name and parameters (all values are strings):

| Request | `setActiveEffectByName` | `setParameter` lines |
|---|---|---|
| fill holes | `'Smoothing'` | `'SmoothingMethod', 'MORPHOLOGICAL_CLOSING'` and `'KernelSizeMm', '3'` |
| remove thin bridges, spikes | `'Smoothing'` | `'SmoothingMethod', 'MORPHOLOGICAL_OPENING'` and `'KernelSizeMm', '3'` |
| median smoothing | `'Smoothing'` | `'SmoothingMethod', 'MEDIAN'` and `'KernelSizeMm', '3'` |
| joint smoothing of all segments at once | `'Smoothing'` | `'SmoothingMethod', 'JOINT_TAUBIN'` and `'JointTaubinSmoothingFactor', '0.5'` (the smoothing factor; any one segment as `'MySegment'`) |
| hollow, shell | `'Hollow'` | `'ShellMode', 'OUTSIDE_SURFACE'` (segment is the outside surface; also `'INSIDE_SURFACE'`, `'MEDIAL_SURFACE'`) and `'ShellThicknessMm', '2'` |
| one segment per island | `'Islands'` | `'Operation', 'SPLIT_ISLANDS_TO_SEGMENTS'` and `'MinimumSize', '1'` (voxels; the default 1000 drops small islands) |
| fill between slices | `'Fill between slices'` | none; set `volume_name = 'MyVolume'` (the loaded image), and write `e.self().onPreview()` on a line before `e.self().onApply()` |

When `DONE` is printed the segment is changed in the scene: reply, and never run the script a second time. The result is in the scene; save a file only if the user asks for one.

These do NOT exist: `e.apply()`, `e.self().apply()`, `w.applyEffect()`, `slicer.modules.segmenteditor.logic().ApplyEffect`, `slicer.util.applySegmentEditorEffect`.
