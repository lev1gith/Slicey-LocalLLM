---
description: Use when the user wants single control points of a markups point list changed: a point deselected, the colors of selected and unselected points, one point locked so that it cannot be moved, one point hidden without deleting it, a point renamed, a new control point with a label added at a position or some mm to the right, left, anterior or superior of an existing labeled point, the control point label format set and the existing points renamed with it (LM-1, LM-2 ...), or the whole point list locked
category: view
sources: 227, 228, 229, 85
---
The state of one point (selected, locked, visible, label) is set on the markups node by point index (0 is the first point); the two colors are on its display node. Load the file in a first script of its own, then send this complete script with the switches set:

```python
# script 1: only put the nodes in the scene
node = slicer.util.loadMarkups(r'C:\data\points.mrk.json')
node.SetName('MyPoints')
print('LOADED', node.GetName(), node.GetID(), [node.GetNthControlPointLabel(i) for i in range(node.GetNumberOfControlPoints())])
```

```python
# script 2: send after the LOADED line
node = slicer.util.getNode('MyPoints')
deselect_points = []         # labels of the points to deselect, such as ['Center']; [] for none
lock_points = []             # labels of the points to lock so that they cannot be moved; [] for none
hide_points = []             # labels of the points to hide without deleting them; [] for none
rename_points = {}           # old label: new label, such as {'Anterior': 'Front'}; {} for none
add_points = {}              # new label: (label of an existing point, offset in mm (R, A, S)), such as {'Upper': ('Tip', (0.0, 0.0, 12.0))}; {} for none. +R is right, +A anterior, +S superior
label_format = None          # such as 'LM-%d' to set the label format and rename all points LM-1, LM-2 ... in their order; None leaves it
lock_whole_list = None       # True locks the whole list, only if the user asks for the list; None leaves it
selected_color = None        # color of the selected points, such as (1.0, 0.0, 0.0); None leaves it
unselected_color = None      # color of the unselected points, such as (0.0, 0.0, 1.0); None leaves it
for i in range(node.GetNumberOfControlPoints()):
    label = node.GetNthControlPointLabel(i)
    if label in deselect_points:
        node.SetNthControlPointSelected(i, False)
    if label in lock_points:
        node.SetNthControlPointLocked(i, True)
    if label in hide_points:
        node.SetNthControlPointVisibility(i, False)
    if label in rename_points:
        node.SetNthControlPointLabel(i, rename_points[label])
    if label_format:
        node.SetNthControlPointLabel(i, label_format.replace('%d', str(i + 1)))
if label_format:
    node.SetControlPointLabelFormat(label_format)
for new_label, (near_label, offset) in add_points.items():
    p = node.GetNthControlPointPosition(node.GetControlPointIndexByLabel(near_label))
    node.AddControlPoint([p[0] + offset[0], p[1] + offset[1], p[2] + offset[2]], new_label)
if lock_whole_list is not None:
    node.SetLocked(lock_whole_list)
d = node.GetDisplayNode()
if selected_color:
    d.SetSelectedColor(selected_color[0], selected_color[1], selected_color[2])
if unselected_color:
    d.SetColor(unselected_color[0], unselected_color[1], unselected_color[2])
print('DONE', node.GetName(), 'list locked', node.GetLocked(), 'format', node.GetControlPointLabelFormat(), 'colors selected', d.GetSelectedColor(), 'unselected', d.GetColor())
for i in range(node.GetNumberOfControlPoints()):
    print(node.GetNthControlPointLabel(i), 'selected', node.GetNthControlPointSelected(i), 'locked', node.GetNthControlPointLocked(i), 'visible', node.GetNthControlPointVisibility(i))
```

When `DONE` and the point lines show the wanted values the task is finished: reply.

These do NOT exist: `d.SetUnselectedColor`, `node.SetNthControlPointColor`, `node.SetNthControlPointVisible`, `node.SetNthControlPointLock`, `node.SetNthControlPointName`, `node.SetLabelFormat`, `node.SetMarkupLabelFormat`, `node.GetControlPointByLabel`, `node.DeselectControlPoint`.
