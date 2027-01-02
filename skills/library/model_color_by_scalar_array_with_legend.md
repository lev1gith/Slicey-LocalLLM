---
description: Use when the user wants a model colored by one of its scalar arrays (point array or cell array, point data), with a color table (Viridis, Plasma, ColdToHotRainbow ...), a fixed manual scalar range, or a color legend (color bar) with a title shown for the model
category: view
sources: 216, 217
---
Scalar coloring is on the model's display node: choose the active scalar array, turn scalar visibility on, then optionally set color table, range and legend. Load the model in a first script of its own (`.vtp`, `.vtk`, `.stl` all load with `slicer.util.loadModel`), then send this complete script:

```python
# script 1: only put the nodes in the scene
model = slicer.util.loadModel(r'C:\data\file.vtp')
model.SetName('MyModel')
print('LOADED', model.GetName(), model.GetID(), 'point arrays',
      [model.GetPolyData().GetPointData().GetArrayName(i) for i in range(model.GetPolyData().GetPointData().GetNumberOfArrays())])
```

```python
# script 2: send after the LOADED line
import vtk
model = slicer.util.getNode('MyModel')
array_name = 'MyArray'          # the scalar array to color by, as the user wrote it
color_table = None              # name of a color table such as 'Viridis'; None keeps the default one
scalar_range = None             # fixed (manual) range such as (0.0, 30.0); None keeps the automatic range of the data
legend_title = None             # title such as 'Height (mm)' to show a color legend for the model; None for no legend
d = model.GetDisplayNode()
in_points = model.GetPolyData().GetPointData().HasArray(array_name)
d.SetActiveScalar(array_name, vtk.vtkAssignAttribute.POINT_DATA if in_points else vtk.vtkAssignAttribute.CELL_DATA)
d.SetScalarVisibility(True)
if color_table:
    d.SetAndObserveColorNodeID(slicer.util.getNode(color_table).GetID())
if scalar_range:
    d.SetScalarRangeFlag(slicer.vtkMRMLDisplayNode.UseManualScalarRange)
    d.SetScalarRange(scalar_range[0], scalar_range[1])
if legend_title:
    legend = slicer.modules.colors.logic().AddDefaultColorLegendDisplayNode(model)
    legend.SetTitleText(legend_title)
    legend.SetVisibility(True)
print('DONE', model.GetName(), 'colored by', d.GetActiveScalarName(), 'scalar visibility', d.GetScalarVisibility(),
      'color table', d.GetColorNodeID(), 'range', d.GetScalarRange(), d.GetScalarRangeFlagAsString(),
      'legend', slicer.modules.colors.logic().GetColorLegendDisplayNode(model) is not None)
```

When `DONE` shows the array name and scalar visibility 1 the task is finished: reply.

These do NOT exist: `model.SetActiveScalar`, `d.SetScalarArray`, `d.SetColorByScalar`, `d.SetActiveScalarName` with one argument only for a new array, `d.SetColorTable`, `d.SetColorMap`, `d.SetScalarRangeMode`, `d.SetScalarBarVisibility`, `slicer.util.getNode('vtkMRMLColorTableNodeViridis')` (get the table by its name `'Viridis'`), `legend.SetTitle`.
