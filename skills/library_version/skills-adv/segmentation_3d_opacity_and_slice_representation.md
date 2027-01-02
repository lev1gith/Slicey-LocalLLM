---
description: Use when the user wants a segmentation shown in the 3D view, shown in 3D but hidden in all the slice views, all of its segments made partly opaque (percent opacity) in the 3D view, or drawn in the slice views with its closed surface instead of the labelmap
category: view
sources: 221, 222, 223
---
A segmentation shows nothing in 3D until its closed surface representation is created. Everything else is on the segmentation's display node. Load the file in a first script of its own with `slicer.util.loadSegmentation(path)`, then send this complete script with the switches set:

```python
# script 1: only put the nodes in the scene
seg = slicer.util.loadSegmentation(r'C:\data\file.seg.nrrd')
seg.SetName('MySegmentation')
print('LOADED', seg.GetName(), seg.GetClassName(), seg.GetID())
```

```python
# script 2: send after the LOADED line
seg = slicer.util.getNode('MySegmentation')
hide_in_slice_views = False        # True hides the segmentation in all the slice views (it stays in 3D)
opacity_3d = None                  # such as 0.4 for 40 % opaque in the 3D view; None leaves the opacity
closed_surface_in_slice_views = False     # True draws the closed surface instead of the labelmap in the slice views
seg.CreateClosedSurfaceRepresentation()   # needed in every case: makes the surface that the 3D view shows
d = seg.GetDisplayNode()
d.SetVisibility(True)
d.SetVisibility3D(True)
if hide_in_slice_views:
    d.SetVisibility2D(False)
if opacity_3d is not None:
    d.SetOpacity3D(opacity_3d)             # all segments, 3D view only
if closed_surface_in_slice_views:
    d.SetPreferredDisplayRepresentationName2D('Closed surface')
print('DONE', seg.GetName(), 'has closed surface', seg.GetSegmentation().ContainsRepresentation('Closed surface'),
      'visible 3D', d.GetVisibility3D(), 'visible in slice views', d.GetVisibility2D(), 'opacity 3D', d.GetOpacity3D(),
      'slice view representation', d.GetPreferredDisplayRepresentationName2D())
```

When `DONE` shows `has closed surface True` and the wanted values the task is finished: reply.

These do NOT exist: `seg.SetVisibility3D`, `seg.Show3D`, `seg.SetOpacity`, `d.SetOpacity3D(sid, value)` (one segment is `d.SetSegmentOpacity3D(sid, value)`), `d.SetSliceVisibility`, `d.SetVisibilitySlice`, `d.SetRepresentation2D`, `d.SetDisplayRepresentation`, `seg.CreateClosedSurface()`, `seg.GetSegmentation().CreateClosedSurfaceRepresentation()`.
