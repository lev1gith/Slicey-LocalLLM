---
description: Use when the user wants a segmentation node created or loaded from a .seg.nrrd file, segments added, renamed, recolored or listed, or a closed-surface (3D) representation built
category: segment
sources: 10, 13, 15, 18
---
A segmentation is a `vtkMRMLSegmentationNode`. Its segments are stored in `segNode.GetSegmentation()`, which is a `vtkSegmentation`. A segment is not a separate scene node.

- **Load** a segmentation file with `slicer.util.loadSegmentation(path)`, then call `SetName` on the result. `loadVolume` does not work for segmentation files.
- **Create** one with `slicer.mrmlScene.AddNewNodeByClass('vtkMRMLSegmentationNode', name)`. Call `CreateDefaultDisplayNodes()`. If there is a volume, call `SetReferenceImageGeometryParameterFromVolumeNode(volumeNode)` so segments use its voxel grid.
- **Add** a segment with `s.AddEmptySegment(segmentId, segmentName, [r, g, b])`. Colors are floats from 0 to 1. It returns the segment ID.
- **Rename or recolor** with `s.GetSegment(segId).SetName(name)` and `SetColor(r, g, b)`.
- **List** with `GetNumberOfSegments()`, `GetNthSegmentID(i)` and `GetNthSegment(i).GetName()`. `GetSegmentIdBySegmentName(name)` returns an empty string when no segment has that name.
- **Closed surface:** `segNode.CreateClosedSurfaceRepresentation()` builds a mesh for every segment. Read one with `segNode.GetClosedSurfaceRepresentation(segId, polyData)`.

These do NOT exist: `segNode.GetSegments()`, `segNode.GetLabelMap()`, `GetNameFromSegmentID`, `GetSegmentName`, `addNewSegment`, `vtkMRMLSegmentNode`, `vtkMRMLLabelVolumeNode`, `slicer.util.addSegmentation`, `slicer.util.createClosedSurfaceRepresentation`, `slicer.modules.coresegmentationmodule`, `slicer.mrmlScene.GetNodesByType`. Don't build the node with `slicer.vtkMRMLSegmentationNode()` and `addNode`.

```python
import vtk
vol = slicer.util.getNode('MyVolume')
seg = slicer.mrmlScene.AddNewNodeByClass('vtkMRMLSegmentationNode', 'MySegmentation')
seg.CreateDefaultDisplayNodes()
seg.SetReferenceImageGeometryParameterFromVolumeNode(vol)
s = seg.GetSegmentation()
sid = s.AddEmptySegment('MySegment', 'MySegment', [1.0, 0.5, 0.0])
print(seg.GetName(), [(s.GetNthSegmentID(i), s.GetNthSegment(i).GetName(), s.GetNthSegment(i).GetColor()) for i in range(s.GetNumberOfSegments())])
# closed surface (only for segments that contain voxels):
ok = seg.CreateClosedSurfaceRepresentation()
pd = vtk.vtkPolyData(); seg.GetClosedSurfaceRepresentation(sid, pd)
print(ok, s.ContainsRepresentation('Closed surface'), pd.GetNumberOfPoints())
```

Before replying, read the printed names, colors and segment count and make sure they match what the user asked for. For a surface, the point count must be above zero.
