---
description: Use when the user wants the histogram of the voxel intensities of a volume computed with a number of bins of equal width (from the minimum to the maximum intensity, or covering a given range), stored in a table with a column of bin centers or bin starts and a column of counts, and shown as a bar plot (bar chart) in a plot view
category: view
sources: 244
---
`numpy.histogram` computes the counts; the table, the bar plot series and the chart are made in the same script. Load the volume in a first script of its own, then send this complete script ONCE:

```python
# script 2: send once after the LOADED line
import numpy as np
import vtk
vol = slicer.util.getNode('MyVolume')
number_of_bins = 40
histogram_range = None            # such as (0.0, 300.0) when the user gives the range that the bins cover; None: from the minimum to the maximum intensity
table_name = 'MyHistogram'
centers_column = 'Intensity'      # name of the first column
first_column_holds = 'centers'    # 'centers' for the bin centers, 'starts' for the lower edge (start) of each bin
bar_plot = True                   # True shows the histogram as a bar plot in a plot view; False makes only the table
counts_column = 'Count'           # name of the column with the number of voxels in each bin
voxels = slicer.util.arrayFromVolume(vol)
if histogram_range is None:
    histogram_range = (float(voxels.min()), float(voxels.max()))
counts, edges = np.histogram(voxels, bins=number_of_bins, range=histogram_range)
centers = (edges[:-1] + edges[1:]) / 2.0 if first_column_holds == 'centers' else edges[:-1]
table = slicer.mrmlScene.AddNewNodeByClass('vtkMRMLTableNode', table_name)
for column_name, values in [(centers_column, centers), (counts_column, counts)]:
    a = vtk.vtkDoubleArray()
    a.SetName(column_name)
    for value in values:
        a.InsertNextValue(float(value))
    table.AddColumn(a)
if bar_plot:
    series = slicer.mrmlScene.AddNewNodeByClass('vtkMRMLPlotSeriesNode', table_name + ' series')
    series.SetAndObserveTableNodeID(table.GetID())
    series.SetXColumnName(centers_column)
    series.SetYColumnName(counts_column)
    series.SetPlotType(slicer.vtkMRMLPlotSeriesNode.PlotTypeScatterBar)     # bars at the X values of the first column
    chart = slicer.mrmlScene.AddNewNodeByClass('vtkMRMLPlotChartNode', table_name + ' chart')
    chart.AddAndObservePlotSeriesNodeID(series.GetID())
    chart.SetXAxisTitle(centers_column)
    chart.SetYAxisTitle(counts_column)
    slicer.modules.plots.logic().ShowChartInLayout(chart)
print('DONE', table.GetName(), 'rows', table.GetNumberOfRows(), 'range', histogram_range, 'first column', [float(c) for c in centers[:3]],
      'largest bin', int(counts.max()), 'at', float(centers[int(counts.argmax())]), 'sum of counts', int(counts.sum()),
      'tables', len(slicer.util.getNodesByClass('vtkMRMLTableNode')))
```

When `DONE` is printed the table (and the bar plot) exist and the task is finished: reply with the printed values. Never send the script again after it succeeded: each run adds another table.

These do NOT exist: `slicer.util.histogram`, `vol.GetHistogram()`, `slicer.util.arrayFromVolume(vol).histogram`, `table.AddColumn('Name', values)`, `slicer.util.updateTableFromArray(table, a, name)` with one name for two columns, `series.SetPlotTypeToBar`, `slicer.vtkMRMLPlotSeriesNode.Bar`, `slicer.modules.plots.logic().ShowChart`.
