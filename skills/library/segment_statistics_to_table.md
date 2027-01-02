---
description: Use when the user wants Segment Statistics: intensity statistics (mean, minimum, maximum, median, standard deviation, how much the intensity varies) of a volume inside segments, segment volumes, the largest segment, centroid, Feret diameter (longest diameter), put in a table, saved as CSV, or written to a text file; measure the volume of a segment (also of a model imported into a segmentation as a segment) and save the result in a table with a name
category: measure
sources: 24, 172, 174, 175, 176, 177, 178, 193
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
# pn.SetParameter("LabelmapSegmentStatisticsPlugin.feret_diameter_mm.enabled", "True")   # only for the Feret (longest) diameter
# pn.SetParameter("LabelmapSegmentStatisticsPlugin.centroid_ras.enabled", "True")        # only for the centroid
logic.computeStatistics()
logic.exportToTable(tbl)
st = logic.getStatistics()
segId = seg.GetSegmentation().GetSegmentIdBySegmentName("MySegment")
print('DONE', segId, 'volume_mm3', st[(segId, "LabelmapSegmentStatisticsPlugin.volume_mm3")],
      'mean', st[(segId, "ScalarVolumeSegmentStatisticsPlugin.mean")], 'stdev', st[(segId, "ScalarVolumeSegmentStatisticsPlugin.stdev")], 'table', tbl.GetName(), tbl.GetNumberOfRows(), 'rows')
```

When the result shows the `DONE` line, the task is finished: reply with the printed numbers. Other measures use the same form: `ScalarVolumeSegmentStatisticsPlugin.min`, `.max`, `.median`, `.stdev`; `LabelmapSegmentStatisticsPlugin.voxel_count`, `.volume_cm3`, `.feret_diameter_mm`, `.centroid_ras` (three numbers R, A, S). Without a volume, leave out the two `vol` lines and the `ScalarVolume` line and read only `LabelmapSegmentStatisticsPlugin` measures.

To save the table itself as a CSV file, add this line to the end of script 2: `print('SAVED', slicer.util.saveNode(tbl, r'C:\data\out\stats.csv'))`.

Only if the user wants single numbers in a text or CSV file of their own, add these lines to the end of script 2 (one line per segment: name, comma, value) and keep the measure that was asked for:

```python
s = seg.GetSegmentation()
with open(r'C:\data\out\result.csv', 'w') as f:
    for sid in s.GetSegmentIDs():
        f.write(s.GetSegment(sid).GetName() + ',' + str(st[(sid, "ScalarVolumeSegmentStatisticsPlugin.mean")]) + '\n')
print('WRITTEN')
```

For one segment write only its values, one per line: `f.write(str(st[(segId, "...")]) + '\n')`. The largest segment is `max(s.GetSegmentIDs(), key=lambda i: st[(i, "LabelmapSegmentStatisticsPlugin.voxel_count")])`; write its name with `s.GetSegment(id).GetName()`.

Notes: the table is created in script 1 only, never in script 2. "Save in a table named X" means this table node in the scene; it is not a file. Statistics are read with a tuple key, `st[(segId, "Plugin.measure")]`; `st[segId]` raises KeyError. Don't build the table by hand: `tbl.AddColumn(name)`, `AddRow` and `InsertCell` fail. These do NOT exist: `slicer.modules.SegmentStatisticsLogic`, `logic.getSegmentIdByName`, `segment.GetVolume()`, `s.GetSegments()`, `segNode.GetSegmentIdBySegmentName` (it is on `segNode.GetSegmentation()`). `pandas` is not installed.
