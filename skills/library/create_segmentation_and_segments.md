---
description: Use when the user wants to create or load a segmentation node, add, rename, recolor or list its segments, or build a closed-surface (3D) representation
category: segment
sources: 10, 12, 13, 15, 17, 18
---
All segment methods belong to the segmentation object `s = segNode.GetSegmentation()`. They are not on the segmentation node and not on a volume. `s.GetNthSegment(i)` needs an integer index. To look up a segment by its ID string, use `s.GetSegment(segId)`. Giving an ID string to `GetNthSegment` raises `TypeError`.

- **Load:** `slicer.util.loadSegmentation(path)`, then call `SetName` on the returned node. `loadVolume` cannot read segmentation files.
- **Create:** `slicer.mrmlScene.AddNewNodeByClass('vtkMRMLSegmentationNode', name)`, then `CreateDefaultDisplayNodes()`. If a volume is involved, call `segNode.SetReferenceImageGeometryParameterFromVolumeNode(volumeNode)` with the node itself, not its ID.
- **Add:** `s.AddEmptySegment(segmentId, segmentName, [r, g, b])` returns the new segment ID. Color components are floats between 0 and 1.
- **Rename or recolor:** `s.GetSegment(segId).SetName(name)` and `s.GetSegment(segId).SetColor(r, g, b)`.
- **List:** `s.GetNumberOfSegments()`, `s.GetNthSegmentID(i)`, `s.GetNthSegment(i).GetName()`. `s.GetSegmentIdBySegmentName(name)` returns `''` if no segment has that name.
- **Closed surface:** `segNode.CreateClosedSurfaceRepresentation()` takes no arguments and builds surfaces for all segments. Read one surface with `segNode.GetClosedSurfaceRepresentation(segId, polyData)`. `s.ContainsRepresentation('Closed surface')` takes a single argument. Only segments that contain voxels produce a surface.

These do NOT exist: `segNode.AddEmptySegment`, `segNode.GetSegmentIdBySegmentName`, `segNode.GetNthSegment`, `s.GetSegments()`, `s.GetID()`, `volumeNode.GetSegmentation()`, `segNode.GetReferenceVolumeNode()`, `slicer.modules.segmentations.logic().GetClosedSurfaceRepresentation`, `GetSegmentName`, `vtkMRMLSegmentNode`, `slicer.util.addSegmentation`. Any `from vtk import vtkMRML...` fails.

Load each file only once. If a later script fails, do not call the loader again, because that adds a duplicate node. Fetch the existing node with `slicer.util.getNode('MyVolume')` and continue.

```python
import vtk
vol = slicer.util.getNode('MyVolume')
seg = slicer.mrmlScene.AddNewNodeByClass('vtkMRMLSegmentationNode', 'MySegmentation')
seg.CreateDefaultDisplayNodes()
seg.SetReferenceImageGeometryParameterFromVolumeNode(vol)
s = seg.GetSegmentation()
sid = s.AddEmptySegment('MySegment', 'MySegment', [1.0, 0.5, 0.0])
print(seg.GetName(), sid, s.GetSegment(sid).GetName(), s.GetSegment(sid).GetColor(), s.GetNumberOfSegments())
# closed surface (only for segments that contain voxels):
ok = seg.CreateClosedSurfaceRepresentation()
pd = vtk.vtkPolyData()
seg.GetClosedSurfaceRepresentation(sid, pd)
print(ok, s.ContainsRepresentation('Closed surface'), pd.GetNumberOfPoints())
```

Before replying, compare the printed node name, segment names, colors and segment count with what the user asked for. When a surface was requested, its point count must be greater than zero.
