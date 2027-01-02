---
description: Use when the user wants intensity statistics (mean, min, max, median, standard deviation) of a volume inside segments, together with segment volumes, computed and optionally saved in a table
category: measure
sources: 24
---
Use these two scripts as they are. Change only the paths and the names; keep every other line and add none. Send script 1, and when its `LOADED` line comes back send script 2 right away: no checking, listing or `dir()` calls in between.

```python
# script 1: only put the nodes in the scene (the files and the empty table)
seg = slicer.util.loadSegmentation(r'C:\data\my.seg.nrrd')
seg.SetName("MySegmentation")
vol = slicer.util.loadVolume(r'C:\data\ct.nrrd')
vol.SetName("MyVolume")
tbl = slicer.mrmlScene.AddNewNodeByClass("vtkMRMLTableNode", "MyTable")
print('LOADED', seg.GetName(), vol.GetName(), 'CREATED', tbl.GetName(), 'segments', seg.GetSegmentation().GetSegmentIDs())
```

```python
# script 2: send after the LOADED line; after an error fix and resend only this script
import SegmentStatistics
seg = slicer.util.getNode("MySegmentation")
vol = slicer.util.getNode("MyVolume")
tbl = slicer.util.getNode("MyTable")
logic = SegmentStatistics.SegmentStatisticsLogic()
pn = logic.getParameterNode()
pn.SetParameter("Segmentation", seg.GetID())
pn.SetParameter("ScalarVolume", vol.GetID())
pn.SetParameter("visibleSegmentsOnly", "False")
logic.computeStatistics()
logic.exportToTable(tbl)
st = logic.getStatistics()
segId = seg.GetSegmentation().GetSegmentIdBySegmentName("MySegment")
print('DONE', segId, 'volume_mm3', st[(segId, "LabelmapSegmentStatisticsPlugin.volume_mm3")],
      'mean', st[(segId, "ScalarVolumeSegmentStatisticsPlugin.mean")], 'table', tbl.GetName(), tbl.GetNumberOfRows(), 'rows')
```

When the result shows the `DONE` line, the task is finished: reply with the printed numbers. Other measures use the same form: `ScalarVolumeSegmentStatisticsPlugin.min`, `.max`, `.median`, `.stdev`.

Notes: the table is created in script 1 only, never in script 2. "Save in a table named X" means this table node in the scene; it is not a file. Statistics are read with a tuple key, `st[(segId, "Plugin.measure")]`; `st[segId]` raises KeyError. Don't build the table by hand: `tbl.AddColumn(name)`, `AddRow` and `InsertCell` fail. These do NOT exist: `slicer.modules.SegmentStatisticsLogic`, `logic.getSegmentIdByName`, `segment.GetVolume()`, `s.GetSegments()`, `segNode.GetSegmentIdBySegmentName` (it is on `segNode.GetSegmentation()`). `pandas` is not installed.
