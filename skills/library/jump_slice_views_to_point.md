---
description: Use when the user wants the slice views centered on, moved to or jumped to a point or position given as RAS (R, A, S) coordinates
category: view
sources: 96
---
One call moves all slice views onto a point. Don't set slice offsets one by one: which coordinate belongs to which view is easy to mix up.

```python
r, a, s = 1.0, 2.0, 3.0                   # the point: R, A, S in mm
slicer.modules.markups.logic().JumpSlicesToLocation(r, a, s, True)   # True also centers the views on the point
print('DONE all slice views jumped to', (r, a, s))
```

When `DONE` is printed the views are on the point: reply. A layout change (for example to four-up) goes into the same script, before the jump: `slicer.app.layoutManager().setLayout(slicer.vtkMRMLLayoutNode.SlicerLayoutFourUpView)`.

These do NOT exist: `slicer.util.jumpSlicesToLocation`, `sliceLogic.JumpSlice`, `sliceNode.SetSliceOffset` (the offset is on the slice logic).
