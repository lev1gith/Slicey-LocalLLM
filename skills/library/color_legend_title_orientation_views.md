---
description: Use when the user wants a color legend (color bar, scalar bar) shown for a volume or model with a title, in horizontal or vertical orientation, with a number of labels, or shown only in one view (only in the Red slice view, not in the other slice views or the 3D view)
category: view
sources: 238, 239
---
The color legend of a node is its color legend display node, made by the Colors module logic. Load the volume in a first script of its own, then send this complete script with the switches set:

```python
# script 2: send after the LOADED line
node = slicer.util.getNode('MyVolume')
title = None                 # legend title such as 'HU'; None leaves the title
horizontal = None            # True for horizontal orientation, False for vertical; None leaves it
number_of_labels = None      # such as 5; None leaves it
only_in_views = []           # such as ['Red'] to show the legend only in the Red slice view ('Yellow', 'Green', and 'View1' for the 3D view); [] shows it in all views
legend = slicer.modules.colors.logic().AddDefaultColorLegendDisplayNode(node)     # returns the legend of the node, a new one only if it has none
legend.SetVisibility(True)
if title is not None:
    legend.SetTitleText(title)
if horizontal is not None:
    legend.SetOrientation(legend.Horizontal if horizontal else legend.Vertical)
if number_of_labels is not None:
    legend.SetNumberOfLabels(number_of_labels)
if only_in_views:
    lm = slicer.app.layoutManager()
    ids = []
    for name in only_in_views:
        if name in ['Red', 'Yellow', 'Green']:
            ids.append(lm.sliceWidget(name).mrmlSliceNode().GetID())       # 'vtkMRMLSliceNodeRed' ...
        else:
            ids.append(lm.threeDWidget(name).mrmlViewNode().GetID())
    legend.SetViewNodeIDs(ids)
print('DONE legend of', node.GetName(), 'visible', legend.GetVisibility(), 'title', legend.GetTitleText(),
      'horizontal', legend.GetOrientation() == legend.Horizontal, 'labels', legend.GetNumberOfLabels(), 'views', legend.GetViewNodeIDs())
```

When `DONE` shows the wanted values the task is finished: reply. `views ()` means all views. A model must first be colored by one of its scalar arrays (recipe `model_color_by_scalar_array_with_legend`, which also makes the legend).

These do NOT exist: `legend.SetTitle`, `legend.SetOrientationToHorizontal`, `legend.SetHorizontal`, `legend.SetLabelCount`, `legend.SetViewNodeID`, `legend.SetVisibleInView`, `slicer.util.showColorLegend`, `node.GetColorLegendDisplayNode()`, `node.GetDisplayNode().SetScalarBarVisibility`, `slicer.modules.colors.logic().CreateColorLegend`.
