---
description: Use when the user wants segment volumes, or intensity statistics (mean, min, max and similar) of a volume inside segments, computed and optionally saved in a table node
category: measure
sources: 24, 25
---
Use the logic of the `SegmentStatistics` module. For every segment it gives the voxel count and the volume in mm3 and cm3. If you also pass a scalar volume, it adds the mean, min, max, standard deviation and median of that volume inside each segment. `exportToTable` fills a `vtkMRMLTableNode` with one row per segment.

These do NOT exist: `segment.GetVolume()`, `segNode.GetSegments()`, `segNode.GetLabels()`, `slicer.util.createDataTable`, `slicer.util.createBinaryMaskFromSegmentation`, `slicer.VolumeManager`, `slicer.misc`. `pandas` is not installed. When the user asks for a table, they mean a table node in the scene, not a text file.

Step 1: load each file once with `slicer.util.loadVolume(path)` or `slicer.util.loadSegmentation(path)`, give the nodes names with `SetName`, and print the segment names. Step 2: compute the statistics in a separate script.

```python
import SegmentStatistics
seg = slicer.util.getNode("MySegmentation")
vol = slicer.util.getNode("MyVolume")   # only for intensity statistics
tbl = slicer.mrmlScene.AddNewNodeByClass("vtkMRMLTableNode", "MyTable")
logic = SegmentStatistics.SegmentStatisticsLogic()
pn = logic.getParameterNode()
pn.SetParameter("Segmentation", seg.GetID())
pn.SetParameter("ScalarVolume", vol.GetID())   # skip this line for volume only
pn.SetParameter("visibleSegmentsOnly", "False")
logic.computeStatistics()
logic.exportToTable(tbl)
st = logic.getStatistics()
for k in st:
    if isinstance(k, tuple) and ("volume" in k[1] or "mean" in k[1]):
        print(k, st[k])
print(tbl.GetName(), tbl.GetNumberOfRows(),
      [tbl.GetColumnName(i) for i in range(tbl.GetNumberOfColumns())])
```

Each statistics key is a tuple `(segmentId, "PluginName.measure")`, such as `"LabelmapSegmentStatisticsPlugin.volume_mm3"` or `"ScalarVolumeSegmentStatisticsPlugin.mean"`.

To double-check a value by hand, get `m = slicer.util.arrayFromSegmentBinaryLabelmap(seg, segmentId, vol)` and `a = slicer.util.arrayFromVolume(vol)`. The mean intensity is `a[m > 0].mean()`. The volume in mm3 is `m.sum()` times the product of `vol.GetSpacing()`.

Before replying, make sure the table node has the name the user asked for and at least one row. Give the user the numbers from the printed output.
