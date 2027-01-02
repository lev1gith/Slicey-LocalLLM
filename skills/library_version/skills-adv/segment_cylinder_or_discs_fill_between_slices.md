---
description: Use when the user wants a segment shaped like a cylinder (rod, tube) with a radius, an axis parallel to S, A or R through a point and a start and end coordinate, or a segment drawn as discs (circles) of a radius on two or a few slices only and then interpolated with "Fill between slices" into a solid tube
category: segment
sources: 318, 324
---
Use these two scripts as they are. Change only the path, the names, the numbers and the settings; keep every other line. Send script 1, and when its `LOADED` line comes back send script 2 right away.

```python
# script 1: only put the nodes in the scene
vol = slicer.util.loadVolume(r'C:\data\ct.nrrd')
vol.SetName('MyVolume')
seg = slicer.mrmlScene.AddNewNodeByClass('vtkMRMLSegmentationNode', 'MySegmentation')
seg.CreateDefaultDisplayNodes()
seg.SetReferenceImageGeometryParameterFromVolumeNode(vol)
print('LOADED', vol.GetName(), vol.GetID(), 'CREATED', seg.GetName(), seg.GetID())
```

```python
# script 2: send after the LOADED line; after an error fix and resend only this script
import vtk, numpy as np
segment_name = 'MySegment'
axis = 'S'                         # the cylinder axis is parallel to this axis: 'R', 'A' or 'S'
center_ras = (-24.0, -24.0, 0.0)   # a point on the axis in mm (R, A, S); the coordinate along the axis itself is ignored
radius = 4.0                       # mm
axis_range = (5.0, 25.0)           # the cylinder reaches from this coordinate to this coordinate along the axis
disc_positions = None              # None: solid cylinder. [8.0, 24.0]: only flat discs on the slices at these coordinates along the axis
fill_between_slices = False        # True: after drawing the discs run "Fill between slices" and apply it (solid tube between the slices)
vol = slicer.util.getNode('MyVolume')
seg = slicer.util.getNode('MySegmentation')
s = seg.GetSegmentation()
m = vtk.vtkMatrix4x4()
vol.GetIJKToRASMatrix(m)
k, j, i = np.indices(slicer.util.arrayFromVolume(vol).shape)
ras = (np.stack([i, j, k, np.ones_like(i)], -1) @ slicer.util.arrayFromVTKMatrix(m).T)[..., :3]     # RAS position of every voxel center
a = 'RAS'.index(axis)
along = ras[..., a]
offset = np.delete(ras - np.array(center_ras), a, axis=-1)
inside_radius = np.linalg.norm(offset, axis=-1) <= radius
if disc_positions:
    half_slice = max(abs(m.GetElement(a, c)) for c in range(3)) / 2.0
    on_slices = np.zeros(along.shape, bool)
    for position in disc_positions:
        on_slices |= np.abs(along - position) < half_slice
    mask = inside_radius & on_slices
else:
    mask = inside_radius & (along >= axis_range[0]) & (along <= axis_range[1])
sid = s.GetSegmentIdBySegmentName(segment_name)
if not sid:
    sid = s.AddEmptySegment('', segment_name)
slicer.util.updateSegmentBinaryLabelmapFromArray(mask.astype(np.uint8), seg, sid, vol)
if fill_between_slices:
    w = slicer.qMRMLSegmentEditorWidget()
    w.setMRMLScene(slicer.mrmlScene)
    en = slicer.mrmlScene.AddNewNodeByClass('vtkMRMLSegmentEditorNode')
    w.setMRMLSegmentEditorNode(en)
    w.setSegmentationNode(seg)
    w.setSourceVolumeNode(vol)
    w.setCurrentSegmentID(sid)
    w.setActiveEffectByName('Fill between slices')
    e = w.activeEffect()
    e.self().onPreview()
    e.self().onApply()
    w.setActiveEffect(None)
    slicer.mrmlScene.RemoveNode(en)
voxels = int(slicer.util.arrayFromSegmentBinaryLabelmap(seg, sid, vol).sum())
print('DONE', segment_name, 'drawn', int(mask.sum()), 'voxels, segment now has', voxels, 'voxels', [s.GetSegment(i).GetName() for i in s.GetSegmentIDs()])
```

| Request | settings |
|---|---|
| cylinder of radius 4 mm, axis parallel to S through R = -24, A = -24, from S = 5 to S = 25 | `axis = 'S'`, `center_ras = (-24.0, -24.0, 0.0)`, `radius = 4.0`, `axis_range = (5.0, 25.0)` |
| disc of radius 6 mm at R = -24, A = -24 on the slices S = 8 and S = 24, then Fill between slices | `axis = 'S'`, `center_ras = (-24.0, -24.0, 0.0)`, `radius = 6.0`, `disc_positions = [8.0, 24.0]`, `fill_between_slices = True` |

When the `DONE` line shows more than zero voxels the task is finished: reply with the printed numbers and do not run the script again. The result may also show a `TypeError ... UnitAwareProperty` text from Slicer's own widgets: that is harmless.

`AddEmptySegment` is a method of `seg.GetSegmentation()`; `seg.AddEmptySegment` does NOT exist. For a sphere or a box use the sphere recipe instead.
