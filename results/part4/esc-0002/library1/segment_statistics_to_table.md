---
description: Use when the user wants segment volumes, or intensity statistics (mean, min, max and similar) of a volume inside segments, computed and optionally saved in a table node
category: measure
sources: 24, 25
---
Compute statistics only with `import SegmentStatistics` and `SegmentStatistics.SegmentStatisticsLogic()`. Let `exportToTable` fill the table. Don't build the table by hand: `tbl.AddColumn(name)`, `AddRow` and `vtkTable.InsertCell` all fail.

Work in two scripts. Script 1 runs once: load files with `slicer.util.loadVolume(path)` or `slicer.util.loadSegmentation(path)`, rename them with `SetName`, and print the segment names. Script 2 is safe to rerun: get the nodes with `getNode`, remove any old table with the same name, and compute. If script 2 fails, fix it and rerun only script 2. Never load the files again.

Statistics keys are tuples `(segmentId, "PluginName.measure")`. A plain string key raises KeyError. If the user only wants segment volumes, no scalar volume is needed, so don't load or invent one.

```python
import SegmentStatistics
seg = slicer.util.getNode("MySegmentation")
vol = slicer.util.getNode("MyVolume")   # only for intensity statistics
for old in slicer.util.getNodesByClass("vtkMRMLTableNode"):
    if old.GetName() == "MyTable":
        slicer.mrmlScene.RemoveNode(old)
tbl = slicer.mrmlScene.AddNewNodeByClass("vtkMRMLTableNode", "MyTable")
logic = SegmentStatistics.SegmentStatisticsLogic()
pn = logic.getParameterNode()
pn.SetParameter("Segmentation", seg.GetID())
pn.SetParameter("ScalarVolume", vol.GetID())   # skip for volume only
pn.SetParameter("visibleSegmentsOnly", "False")
logic.computeStatistics()
logic.exportToTable(tbl)
st = logic.getStatistics()
segId = seg.GetSegmentation().GetSegmentIdBySegmentName("MySegment")
print(segId, st[(segId, "LabelmapSegmentStatisticsPlugin.volume_mm3")])
print(st.get((segId, "ScalarVolumeSegmentStatisticsPlugin.mean")))
print(tbl.GetName(), tbl.GetNumberOfRows(), [tbl.GetColumnName(i) for i in range(tbl.GetNumberOfColumns())])
```

These do NOT exist: `slicer.modules.SegmentStatisticsLogic`, `slicer.modules.segmentstatistics.logic().getParameterNode()`, `slicer.modules.segmentations.logic().getParameterNode()`, `from Slicer...`, `logic.getSegmentIdByName`, `segment.GetVolume()`, `segNode.GetSegments()`, `segNode.GetSegmentIdBySegmentName`. `GetSegmentIdBySegmentName` is on `segNode.GetSegmentation()`. `s.GetNthSegment(i)` takes an index, not an ID; use `s.GetSegment(segId)` for an ID. `pandas` is not installed.

Before replying, confirm that exactly one table has the requested name and that it has at least one row. Confirm that each file was loaded only once. Report the printed numbers to the user.
