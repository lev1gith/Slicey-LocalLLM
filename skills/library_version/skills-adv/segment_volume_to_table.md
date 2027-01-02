---
description: Use when the user wants the volume (size in mm3 or cm3, voxel count) of segments measured, and optionally saved in a table
category: measure
sources: 25
---
Use these two scripts as they are. Change only the paths and the names; keep every other line and add none. Send script 1, and when its `LOADED` line comes back send script 2 right away: no checking, listing or `dir()` calls in between.

```python
# script 1: only put the nodes in the scene (the file and the empty table)
seg = slicer.util.loadSegmentation(r'C:\data\my.seg.nrrd')
seg.SetName("MySegmentation")
tbl = slicer.mrmlScene.AddNewNodeByClass("vtkMRMLTableNode", "MyTable")
print('LOADED', seg.GetName(), 'CREATED', tbl.GetName(), 'segments', seg.GetSegmentation().GetSegmentIDs())
```

```python
# script 2: send after the LOADED line; after an error fix and resend only this script
import SegmentStatistics
seg = slicer.util.getNode("MySegmentation")
tbl = slicer.util.getNode("MyTable")
logic = SegmentStatistics.SegmentStatisticsLogic()
pn = logic.getParameterNode()
pn.SetParameter("Segmentation", seg.GetID())
pn.SetParameter("visibleSegmentsOnly", "False")
logic.computeStatistics()
logic.exportToTable(tbl)
st = logic.getStatistics()
segId = seg.GetSegmentation().GetSegmentIdBySegmentName("MySegment")
print('DONE', segId, 'volume_mm3', st[(segId, "LabelmapSegmentStatisticsPlugin.volume_mm3")],
      'voxels', st[(segId, "LabelmapSegmentStatisticsPlugin.voxel_count")], 'table', tbl.GetName(), tbl.GetNumberOfRows(), 'rows')
```

When the result shows the `DONE` line, the task is finished: reply with the printed numbers. No volume file is needed for segment volumes.

Notes: the table is created in script 1 only, never in script 2. "Save in a table named X" means this table node in the scene; it is not a file. Statistics are read with a tuple key, `st[(segId, "Plugin.measure")]`; `st[segId]` raises KeyError. Don't build the table by hand: `tbl.AddColumn(name)`, `AddRow` and `InsertCell` fail. These do NOT exist: `slicer.modules.SegmentStatisticsLogic`, `logic.getSegmentIdByName`, `segment.GetVolume()`, `s.GetSegments()`, `segNode.GetSegmentIdBySegmentName` (it is on `segNode.GetSegmentation()`). `pandas` is not installed.
