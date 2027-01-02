---
description: Use when the user wants to create or load a segmentation node, add, rename, recolor or list its segments, or build a closed-surface (3D) representation and show segments in the 3D view; for example create a segmentation named X using a volume's geometry, then add an empty segment named Y with an RGB color
category: segment
sources: 10, 12, 13, 15, 17, 18
---
All segment methods belong to the segmentation object `s = segNode.GetSegmentation()`. They are not on the segmentation node and not on a volume. Segments are addressed by their ID string: `s.GetSegmentIDs()` returns all IDs and `s.GetSegment(segId)` one segment. Don't use `GetNthSegment`; it raises `TypeError` when given an ID.

- **Load:** `slicer.util.loadSegmentation(r'C:\data\file.nrrd')`, then call `SetName` on the returned node. `loadVolume` cannot read segmentation files.
- **Create:** `slicer.mrmlScene.AddNewNodeByClass('vtkMRMLSegmentationNode', name)`, then `CreateDefaultDisplayNodes()`. If a volume is involved, call `segNode.SetReferenceImageGeometryParameterFromVolumeNode(volumeNode)` with the node itself, not its ID.
- **Add:** `s.AddEmptySegment(segmentId, segmentName, [r, g, b])` returns the new segment ID. Color components are floats between 0 and 1.
- **Rename or recolor:** `s.GetSegment(segId).SetName(name)` and `s.GetSegment(segId).SetColor(r, g, b)`.
- **List:** `print([(i, s.GetSegment(i).GetName()) for i in s.GetSegmentIDs()])`. `s.GetSegmentIdBySegmentName(name)` returns `''` if no segment has that name.
- **Show in 3D:** build the closed surface, then `d = segNode.GetDisplayNode()`, `d.SetVisibility3D(True)`, `d.SetSegmentVisibility(segId, True)`. Nothing else is needed; don't touch the 3D widget.
- **Closed surface:** `segNode.CreateClosedSurfaceRepresentation()` takes no arguments and builds surfaces for all segments. Read one surface with `segNode.GetClosedSurfaceRepresentation(segId, polyData)`. `s.ContainsRepresentation('Closed surface')` takes a single argument. Only segments that contain voxels produce a surface.

These do NOT exist: `segNode.AddEmptySegment`, `segNode.GetSegmentIdBySegmentName`, `segNode.GetNthSegment`, `s.GetSegments()`, `s.GetID()`, `volumeNode.GetSegmentation()`, `segNode.GetReferenceVolumeNode()`, `slicer.modules.segmentations.logic().GetClosedSurfaceRepresentation`, `GetSegmentName`, `vtkMRMLSegmentNode`, `slicer.util.addSegmentation`.

```python
# script 1: only put the nodes in the scene
vol = slicer.util.loadVolume(r'C:\data\file.nrrd')
vol.SetName('MyVolume')
seg = slicer.mrmlScene.AddNewNodeByClass('vtkMRMLSegmentationNode', 'MySegmentation')   # or slicer.util.loadSegmentation(r'C:\data\my.seg.nrrd')
seg.CreateDefaultDisplayNodes()
seg.SetReferenceImageGeometryParameterFromVolumeNode(vol)
print('LOADED', vol.GetName(), 'CREATED', seg.GetName(), seg.GetID())
```

```python
# script 2: send after the LOADED line; after an error fix and resend only this script
import vtk
seg = slicer.util.getNode('MySegmentation')
s = seg.GetSegmentation()
sid = s.AddEmptySegment('MySegment', 'MySegment', [1.0, 0.5, 0.0])
print(seg.GetName(), sid, s.GetSegment(sid).GetName(), s.GetSegment(sid).GetColor(), s.GetNumberOfSegments())
# closed surface (only for segments that contain voxels):
ok = seg.CreateClosedSurfaceRepresentation()
pd = vtk.vtkPolyData()
seg.GetClosedSurfaceRepresentation(sid, pd)
d = seg.GetDisplayNode()
d.SetVisibility3D(True)   # show the surfaces in the 3D view
d.SetSegmentVisibility(sid, True)
print(ok, s.ContainsRepresentation('Closed surface'), pd.GetNumberOfPoints(), d.GetVisibility3D())
```

When script 1 has printed its line, the nodes exist: never load or create them again. Before replying, compare the printed node name, segment names, colors and segment count with what the user asked for. When a surface was requested, its point count must be greater than zero.
