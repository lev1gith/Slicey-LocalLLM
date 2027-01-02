---
description: Use when the user wants a new custom color table (color node, lookup table) created with named entries, each with a label value, a name, an RGB color and an opacity (transparent or opaque), and a label map volume or a volume displayed with this color table
category: view
sources: 208
---
A color table is a `vtkMRMLColorTableNode`; entry number = label value. Load the label map in a first script of its own with `slicer.util.loadLabelVolume(path)`, then send this complete script once:

```python
# script 1: only put the nodes in the scene
labels = slicer.util.loadLabelVolume(r'C:\data\labels.nrrd')
labels.SetName('MyLabels')
print('LOADED', labels.GetName(), labels.GetClassName(), labels.GetID())
```

```python
# script 2: send after the LOADED line
labels = slicer.util.getNode('MyLabels')
entries = [                          # one line per entry: (name, red, green, blue, opacity), floats 0..1; the first line is value 0
    ('Background', 0.0, 0.0, 0.0, 0.0),     # opacity 0.0 is fully transparent
    ('First', 1.0, 0.0, 0.0, 1.0),          # opacity 1.0 is opaque
    ('Second', 1.0, 1.0, 1.0, 1.0),
]
table = slicer.mrmlScene.AddNewNodeByClass('vtkMRMLColorTableNode', 'MyColors')
table.SetTypeToUser()
table.SetNumberOfColors(len(entries))
for value, (name, r, g, b, opacity) in enumerate(entries):
    table.SetColor(value, name, r, g, b, opacity)
labels.GetDisplayNode().SetAndObserveColorNodeID(table.GetID())       # display the label map with the new table
print('DONE', table.GetName(), table.GetNumberOfColors(), 'entries', [table.GetColorName(i) for i in range(table.GetNumberOfColors())],
      'used by', labels.GetName(), labels.GetDisplayNode().GetColorNodeID() == table.GetID())
```

When `DONE` shows the table name, the entries and `True` the task is finished: reply. Do not send script 2 again after it succeeded: that would make a second table with the same name.

These do NOT exist: `slicer.util.createColorTable`, `table.AddColor(name, r, g, b)` with a name first, `table.SetColorName` before `SetNumberOfColors`, `labels.SetColorTable`, `labels.SetAndObserveColorNodeID` (it is on the display node), `slicer.modules.colors.logic().CreateColorTable`.
