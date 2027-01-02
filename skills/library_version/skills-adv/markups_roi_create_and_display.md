---
description: Use when the user wants a markups ROI (box) created with a name, a center and a size in mm, and its display set: color, fill opacity, outline opacity, or its interaction handles hidden or shown
category: view
sources: 230
---
Send this ONE complete script; it creates the ROI and sets its display. Do not create the ROI in a separate lookup script: every `AddNewNodeByClass` call adds one more ROI with the same name.

```python
roi = slicer.mrmlScene.AddNewNodeByClass('vtkMRMLMarkupsROINode', 'MyROI')
roi.SetCenter(0.0, 0.0, 0.0)             # center R, A, S
roi.SetSize(40.0, 30.0, 20.0)            # full size along R, A, S in mm
color = None                 # such as (0.0, 1.0, 0.0) for green; None keeps the default color
fill_opacity = None          # such as 0.1; None leaves it
outline_opacity = None       # such as 1.0; None leaves it
handles_visible = None       # False hides the interaction handles, True shows them; None leaves them
d = roi.GetDisplayNode()
if color:
    d.SetSelectedColor(color[0], color[1], color[2])     # a new ROI is selected, so this is the color it is drawn in
    d.SetColor(color[0], color[1], color[2])             # color when not selected; set both
if fill_opacity is not None:
    d.SetFillOpacity(fill_opacity)
if outline_opacity is not None:
    d.SetOutlineOpacity(outline_opacity)
if handles_visible is not None:
    d.SetHandlesInteractive(handles_visible)
print('DONE', roi.GetName(), 'center', roi.GetCenter(), 'size', roi.GetSize(), 'color', d.GetSelectedColor(), 'fill', d.GetFillOpacity(),
      'outline', d.GetOutlineOpacity(), 'handles', d.GetHandlesInteractive(),
      'ROIs with this name', len([n for n in slicer.util.getNodesByClass('vtkMRMLMarkupsROINode') if n.GetName() == roi.GetName()]))
```

When `DONE` shows the wanted values and 1 ROI with this name the task is finished: reply. To change an ROI that already exists, replace the first line by `roi = slicer.util.getNode('MyROI')`.

These do NOT exist: `d.SetOpacity2DFill`, `d.SetOpacity2DOutline`, `d.SetFillColor`, `d.SetOutlineColor`, `d.SetHandlesVisible`, `d.SetInteractionHandlesVisibility`, `roi.SetHandlesVisible`, `roi.GetMarkupNode()`, `slicer.modules.markups.logic().HideInteractionHandles`, `roi.SetRadius`, `roi.SetXYZ` (those are of the old annotation ROI).
