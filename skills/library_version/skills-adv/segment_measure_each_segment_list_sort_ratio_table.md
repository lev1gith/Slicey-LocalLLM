---
description: Use when the user wants one measure for every segment (each of the segments) of a segmentation, without an image: the surface area or the volume (mm3, cm3) or the largest diameter of each segment, written one line per segment (name, comma, value) to a csv or text file, sorted from the largest to the smallest, as a table node with exactly two columns, the ratio of two segments (how many times larger), or the labelmap volume and the closed surface volume of a segment
category: measure
sources: 347, 348, 353, 358, 364
---
Use these two scripts as they are; change only the path, the names, `key`, the switches and the file path.

```python
# script 1: only load
seg = slicer.util.loadSegmentation(r'C:\data\my.seg.nrrd')
seg.SetName('MySegmentation')
print('LOADED', seg.GetName(), [seg.GetSegmentation().GetSegment(i).GetName() for i in seg.GetSegmentation().GetSegmentIDs()])
```

```python
# script 2: send after the LOADED line
import vtk
import SegmentStatistics
seg = slicer.util.getNode('MySegmentation')
s = seg.GetSegmentation()
seg.CreateClosedSurfaceRepresentation()
logic = SegmentStatistics.SegmentStatisticsLogic()
pn = logic.getParameterNode()
pn.SetParameter('Segmentation', seg.GetID())
pn.SetParameter('LabelmapSegmentStatisticsPlugin.feret_diameter_mm.enabled', 'True')
pn.SetParameter('LabelmapSegmentStatisticsPlugin.surface_area_mm2.enabled', 'True')
logic.computeStatistics()
st = logic.getStatistics()
LAB = 'LabelmapSegmentStatisticsPlugin.'            # measures: volume_mm3, volume_cm3, voxel_count, surface_area_mm2, feret_diameter_mm (largest diameter)
SURF = 'ClosedSurfaceSegmentStatisticsPlugin.'      # measures: volume_mm3, volume_cm3, surface_mm2
key = LAB + 'volume_mm3'                            # the measure that was asked for
value = {s.GetSegment(i).GetName(): st[(i, key)] for i in s.GetSegmentIDs()}      # segment name -> number
names = list(value)

sort_largest_first = False       # True: lines sorted from the largest to the smallest value
ratio_of = None                  # ('MySegmentA', 'MySegmentB'): write only value of A divided by value of B, 2 decimals
both_volumes_of = None           # 'MySegment': write the lines 'labelmap: <volume>' and 'surface: <volume>' of that segment
table_columns = None             # ('Segment', 'Volume cm3'): no file, but a table node with exactly these two columns
if sort_largest_first:
    names.sort(key=lambda n: value[n], reverse=True)
lines = [n + ',' + str(value[n]) for n in names]                 # one line per segment: name, comma, value
if ratio_of:
    lines = [str(round(value[ratio_of[0]] / value[ratio_of[1]], 2))]
if both_volumes_of:
    sid = s.GetSegmentIdBySegmentName(both_volumes_of)
    lines = ['labelmap: ' + str(st[(sid, LAB + 'volume_mm3')]), 'surface: ' + str(st[(sid, SURF + 'volume_mm3')])]
if table_columns:
    tbl = slicer.mrmlScene.GetFirstNodeByName('MyTable') or slicer.mrmlScene.AddNewNodeByClass('vtkMRMLTableNode', 'MyTable')
    tbl.RemoveAllColumns()
    name_col = vtk.vtkStringArray()
    name_col.SetName(table_columns[0])
    value_col = vtk.vtkDoubleArray()
    value_col.SetName(table_columns[1])
    for n in names:
        name_col.InsertNextValue(n)
        value_col.InsertNextValue(value[n])
    tbl.AddColumn(name_col)
    tbl.AddColumn(value_col)
    print('TABLE', tbl.GetName(), tbl.GetNumberOfRows(), 'rows')
else:
    with open(r'C:\data\out\result.csv', 'w') as f:
        f.write('\n'.join(lines) + '\n')
print('DONE', key, lines)
```

When `DONE` is printed the file is written (or the table is filled): reply with the printed values and do not run it again.

Notes: `logic.exportToTable` makes many columns; for a table with chosen columns use `table_columns`. Statistics are read with a tuple key, `st[(segmentId, key)]`. These do NOT exist: `segment.GetVolume()`, `segment.GetSurfaceArea()`, `s.GetSegmentStatistics`, `tbl.AddColumn(name)` with a text, `tbl.AddRow`. `pandas` is not installed.
