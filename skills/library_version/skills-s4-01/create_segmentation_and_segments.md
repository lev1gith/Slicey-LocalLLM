---
description: Use when the user wants to create or load a segmentation node; add, rename, recolor or list segments; build a closed-surface (3D) representation; or show, hide or set the opacity of segments in the 3D or slice views
category: segment
sources: 10, 12, 13, 15, 17, 18, esc-0023
---
Segment methods live on the segmentation object `s = segNode.GetSegmentation()`. They are not on the segmentation node and not on a volume. `s.GetNthSegment(i)` takes an integer index. To get a segment from its ID string, use `s.GetSegment(segId)`. Passing an ID string to `GetNthSegment` raises `TypeError`.

- **Load:** `slicer.util.loadSegmentation(path)`, then call `SetName` on the returned node. `loadVolume` cannot read segmentation files.
- **Create:** `slicer.mrmlScene.AddNewNodeByClass('vtkMRMLSegmentationNode', name)`, then `CreateDefaultDisplayNodes()`. To link it to a volume, call `segNode.SetReferenceImageGeometryParameterFromVolumeNode(volumeNode)` with the node itself, not its ID.
- **Add:** `s.AddEmptySegment(segmentId, segmentName, [r, g, b])` returns the new segment ID. Color values are floats from 0 to 1.
- **Rename or recolor:** `s.GetSegment(segId).SetName(name)` and `s.GetSegment(segId).SetColor(r, g, b)`.
- **List:** `s.GetNumberOfSegments()`, `s.GetNthSegmentID(i)`, `s.GetNthSegment(i).GetName()`. `s.GetSegmentIdBySegmentName(name)` returns `''` when no segment has that name.
- **Closed surface:** `segNode.CreateClosedSurfaceRepresentation()` takes no arguments and builds surfaces for every segment. Read one surface with `segNode.GetClosedSurfaceRepresentation(segId, polyData)`. `s.ContainsRepresentation('Closed surface')` takes one argument. Empty segments produce no surface.
- **Display:** the whole segmentation has ONE display node, `d = segNode.GetDisplayNode()` (call `CreateDefaultDisplayNodes()` first). Per-segment settings take a segment ID: `d.SetSegmentVisibility(segId, True/False)`, `d.SetSegmentOpacity3D(segId, v)`, `d.SetSegmentOpacity2DFill(segId, v)`, `d.SetSegmentOpacity(segId, v)` (all views). For 3D, also call `d.SetVisibility3D(True)` and `d.SetPreferredDisplayRepresentationName3D('Closed surface')`. To show a single segment, loop over all IDs and set visibility to `segId == wantedId`.

These do NOT exist: `segment.GetDisplayNode()`, `segNode.GetDefaultSegmentationDisplayNode()`, `logic.GetSegmentDisplayNode`, `view.GetScene()`, `segNode.AddEmptySegment`, `segNode.GetSegmentIdBySegmentName`, `segNode.GetNthSegment`, `s.GetSegments()`, `s.GetID()`, `volumeNode.GetSegmentation()`, `segNode.GetReferenceVolumeNode()`, `GetSegmentName`, `vtkMRMLSegmentNode`, `slicer.util.addSegmentation`. Don't create color nodes to color a segment. Any `from vtk import vtkMRML...` fails.

Look the node up by name before loading, so a rerun does not load the file twice.

```python
import vtk
found = [n for n in slicer.util.getNodesByClass('vtkMRMLSegmentationNode') if n.GetName() == 'MySegmentation']
seg = found[0] if found else slicer.util.loadSegmentation(path)
seg.SetName('MySegmentation')
seg.CreateDefaultDisplayNodes()
s = seg.GetSegmentation()
# to add a new segment instead: sid = s.AddEmptySegment('MySegment', 'MySegment', [1.0, 0.5, 0.0])
sid = s.GetSegmentIdBySegmentName('MySegment')
ok = seg.CreateClosedSurfaceRepresentation()
d = seg.GetDisplayNode()
d.SetVisibility(True)
d.SetVisibility3D(True)
d.SetPreferredDisplayRepresentationName3D('Closed surface')
for i in range(s.GetNumberOfSegments()):
    x = s.GetNthSegmentID(i)
    d.SetSegmentVisibility(x, x == sid)   # only when the user wants just this segment shown
d.SetSegmentOpacity3D(sid, 0.5)
pd = vtk.vtkPolyData()
seg.GetClosedSurfaceRepresentation(sid, pd)
print(ok, sid, s.ContainsRepresentation('Closed surface'), pd.GetNumberOfPoints())
print([(s.GetNthSegment(i).GetName(), d.GetSegmentVisibility(s.GetNthSegmentID(i)), d.GetSegmentOpacity3D(s.GetNthSegmentID(i))) for i in range(s.GetNumberOfSegments())])
print([n.GetName() for n in slicer.util.getNodesByClass('vtkMRMLSegmentationNode')])
```

Before replying, compare the printed node name, segment names, colors, visibility and opacity with what the user asked for. If the segment ID is `''`, the name was not found. If a surface was requested, its point count must be above zero. The user usually expects exactly one segmentation node with the requested name.
