---
description: Use when the user wants a segment or segmentation hidden or shown, or its display changed: outline only, no fill, 2D fill or outline opacity, shown only in one view (red slice view only), segment color, or shown in the 3D view
category: view
sources: 76, 91, 106, 107, 115
---
Segment display settings are on the segmentation's display node, `seg.GetDisplayNode()`, not on the segment and not on `seg.GetSegmentation()`. Hiding never deletes anything. Find the segment id by name first.

```python
# script 2: send after the LOADED line of the loading script
seg = slicer.util.getNode('MySegmentation')
d = seg.GetDisplayNode()
sid = seg.GetSegmentation().GetSegmentIdBySegmentName('MySegment')
d.SetSegmentVisibility(sid, False)       # hide one segment everywhere (True shows it)
# d.SetVisibility2DFill(False)           # slice views: no fill for all segments ...
# d.SetVisibility2DOutline(True)         # ... outline stays
# d.SetSegmentVisibility2DFill(sid, False)      # this one segment as an outline only (no fill) in the slice views
# d.SetSegmentVisibility2DOutline(sid, False)   # this one segment as a fill only (no outline); other segments: get their own sid
# d.SetSegmentVisibility3D(sid, False)   # one segment, 3D view only
# d.SetSegmentOpacity2DFill(sid, 0.3)    # one segment's fill opacity in slice views
# d.SetOpacity2DFill(0.2)                # fill opacity of the whole segmentation in slice views
# d.SetOpacity2DOutline(1.0)             # outline opacity of the whole segmentation
# seg.CreateClosedSurfaceRepresentation(); d.SetVisibility3D(True)   # show in the 3D view: BOTH calls are needed, nothing shows in 3D without the first
# d.SetVisibility2D(False)               # hide in all the slice views (3D stays)
# d.SetOpacity3D(0.4)                    # all segments 40 % opaque in the 3D view (also needs the CreateClosedSurfaceRepresentation line)
# d.SetViewNodeIDs(['vtkMRMLSliceNodeRed'])   # show only in the Red slice view (Yellow, Green: same pattern; 3D view: 'vtkMRMLViewNode1')
print('DONE', sid, 'visible', d.GetSegmentVisibility(sid), 'fill', d.GetVisibility2DFill(), 'outline', d.GetVisibility2DOutline())
```

**Segment colors and 3D display** (script 1 loads with `seg = slicer.util.loadSegmentation(path)`, also for a label map file, never `loadLabelVolume`; then this complete script 2; one `SetColor` line per segment, floats 0..1):

```python
seg = slicer.util.getNode('MySegmentation')
s = seg.GetSegmentation()
s.GetSegment(s.GetSegmentIdBySegmentName('Segment_1')).SetColor(0.0, 1.0, 0.0)    # green
s.GetSegment(s.GetSegmentIdBySegmentName('Segment_2')).SetColor(0.0, 0.0, 1.0)    # blue
seg.CreateClosedSurfaceRepresentation()       # needed: nothing shows in 3D without this line
seg.GetDisplayNode().SetVisibility3D(True)
print('DONE', [(s.GetSegment(i).GetName(), s.GetSegment(i).GetColor()) for i in s.GetSegmentIDs()], '3D', seg.GetDisplayNode().GetVisibility3D())
```

Keep only the lines the request needs. When `DONE` shows the wanted values the task is finished: reply.

These do NOT exist: `segment.SetVisibility`, `segment.GetDisplayNode()`, `seg.GetSegmentation().SetSegmentOpacity`, `seg.SetSegmentVisibility`, `d.SetFillVisibility`, `d.SetOutlineOnly`, `s.GetSegments()`, `d.SetSegmentColor`, `seg.SetSegmentColor`.
