---
description: Use when the user wants a plot (chart, graph) of table columns shown in a plot view: a new table created with columns of given values or a CSV file loaded as a table, one column plotted against another (X axis) as a connected line or as separate circle markers without a line, with a plot series name, a color, a chart name, a chart title and X and Y axis titles
category: view
sources: 242, 243
---
A plot needs three nodes: a table, a plot series (which columns, line or markers) and a plot chart (titles) that is shown in a plot view. Script 1 makes the table ONCE; choose `csv_file` or `columns`:

```python
# script 1: the table, from a CSV file or from values
import vtk
csv_file = None              # path of a CSV file such as r'C:\data\file.csv' to load as the table; None to make a new table from columns
columns = {'Time': [1, 2, 3], 'Value': [2.0, 2.5, 3.1]}       # column name: values, for a new table
if csv_file:
    table = slicer.util.loadTable(csv_file)
    table.SetName('MyTable')
    for i in range(table.GetNumberOfColumns()):
        table.SetColumnType(table.GetColumnName(i), vtk.VTK_DOUBLE)     # a CSV file loads as text columns; a plot needs numbers
else:
    table = slicer.mrmlScene.AddNewNodeByClass('vtkMRMLTableNode', 'MyTable')
    for column_name, values in columns.items():
        a = vtk.vtkDoubleArray()
        a.SetName(column_name)
        for value in values:
            a.InsertNextValue(float(value))
        table.AddColumn(a)
print('LOADED', table.GetName(), table.GetID(), 'columns', [table.GetColumnName(i) for i in range(table.GetNumberOfColumns())], 'rows', table.GetNumberOfRows())
```

```python
# script 2: send ONCE after the LOADED line; it makes the series and the chart and shows the chart
table = slicer.util.getNode('MyTable')
x_column = 'Time'            # column on the X axis
y_column = 'Value'           # column that is plotted
series_name = 'MySeries'     # name of the plot series
chart_name = 'MyChart'       # name of the chart
line_style = 'Solid'         # 'Solid': points connected by a line; 'None': no connecting line
marker_style = 'None'        # 'None': no markers; 'Circle': a circle marker at each point (use with line_style 'None' for separate markers)
color = None                 # such as (1.0, 0.0, 0.0) for red; None keeps the default color
chart_title = None           # title above the chart such as 'My title'; None for no title
x_axis_title = None          # such as 'Position (mm)'; None for no axis title
y_axis_title = None
P = slicer.vtkMRMLPlotSeriesNode
series = slicer.mrmlScene.AddNewNodeByClass('vtkMRMLPlotSeriesNode', series_name)
series.SetAndObserveTableNodeID(table.GetID())
series.SetXColumnName(x_column)
series.SetYColumnName(y_column)
series.SetPlotType(P.PlotTypeScatter)             # scatter is the type that uses the X column, for lines and for markers
series.SetLineStyle(getattr(P, 'LineStyle' + line_style))
series.SetMarkerStyle(getattr(P, 'MarkerStyle' + marker_style))
if color:
    series.SetColor(color[0], color[1], color[2])
chart = slicer.mrmlScene.AddNewNodeByClass('vtkMRMLPlotChartNode', chart_name)
chart.AddAndObservePlotSeriesNodeID(series.GetID())
if chart_title:
    chart.SetTitle(chart_title)
if x_axis_title:
    chart.SetXAxisTitle(x_axis_title)
if y_axis_title:
    chart.SetYAxisTitle(y_axis_title)
slicer.modules.plots.logic().ShowChartInLayout(chart)       # switches to a layout with a plot view and shows the chart
print('DONE series', series.GetName(), series.GetXColumnName(), series.GetYColumnName(), 'line', series.GetLineStyleAsString(series.GetLineStyle()),
      'marker', series.GetMarkerStyleAsString(series.GetMarkerStyle()), 'chart', chart.GetName(), chart.GetTitle(),
      'tables', len(slicer.util.getNodesByClass('vtkMRMLTableNode')), 'series', len(slicer.util.getNodesByClass('vtkMRMLPlotSeriesNode')))
```

When `DONE` is printed the plot is made and shown and the task is finished: reply. Never send a successful script again: each run adds another table or series.

These do NOT exist: `slicer.util.createTable`, `slicer.util.addTable`, `table.AddColumn('Name', values)`, `table.SetColumnName` before the column exists, `slicer.util.plotTable`, `series.SetTableNode`, `series.SetXColumn`, `series.SetPlotTypeToLine` for an X-Y plot (`PlotTypeLine` ignores the X column), `chart.AddPlotSeriesNode`, `chart.SetName` as the title, `slicer.modules.plots.logic().ShowChart`, `lm.plotWidget(0).setChart`.
