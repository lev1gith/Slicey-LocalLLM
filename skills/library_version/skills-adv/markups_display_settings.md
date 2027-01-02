---
description: Use when the user wants the look of markups changed: color of points, lines or curves (make the points yellow, red, green), point labels (text labels) hidden or shown, glyph size, text size, line thickness, or the properties label (name and measurement text next to a line or curve) hidden
category: view
sources: 110, 119
---
Markups display settings are on the display node, `node.GetDisplayNode()`. Create or load the markup in a first script (recipe `create_markups_nodes`), then send one script with only the lines that were asked for:

```python
# script 1 when a new line is asked for (no file to load): create it with its two end points
line = slicer.mrmlScene.AddNewNodeByClass('vtkMRMLMarkupsLineNode', 'MyMarkup')
line.AddControlPoint([0.0, 0.0, 0.0])
line.AddControlPoint([40.0, 0.0, 0.0])
print('CREATED', line.GetName(), line.GetNumberOfControlPoints(), 'points')
```

```python
node = slicer.util.getNode('MyMarkup')
d = node.GetDisplayNode()
d.SetSelectedColor(1.0, 1.0, 0.0)        # color of the points and lines as they are normally shown (floats 0..1; yellow here)
d.SetColor(1.0, 1.0, 0.0)                # color of unselected points; set both
d.SetPointLabelsVisibility(False)        # hide the text label of every point
d.SetPropertiesLabelVisibility(False)    # hide the name / length text next to a line, curve or plane
d.SetLineThickness(0.5)                  # line thickness
d.SetGlyphScale(3.0)                     # point size
d.SetTextScale(4.0)                      # label text size
print('DONE', node.GetName(), 'color', d.GetSelectedColor(), 'point labels', d.GetPointLabelsVisibility(), 'properties label', d.GetPropertiesLabelVisibility(), 'thickness', d.GetLineThickness())
```

When `DONE` shows the wanted values the task is finished: reply.

These do NOT exist: `node.SetColor`, `node.SetLabelsVisible`, `d.SetLabelVisibility`, `d.SetTextVisibility`, `d.SetLineWidth`, `node.SetNthControlPointColor`, `d.SetPointColor`.
