---
description: Use when the user wants a slice view reformatted to an oblique plane given by a normal and a point the plane must pass through, several slice views put at given levels (Red, Yellow and Green all axial at S = 8, 16, 24 mm), or the scroll step of a slice view changed with a prescribed slice spacing in mm
category: view
sources: 199, 200, 202
---
The plane of a slice view is on its slice node, `slicer.app.layoutManager().sliceWidget('Red').mrmlSliceNode()`. Load the volume in a first script of its own (it is then shown in all slice views), then send this complete script with the three switches set:

```python
# script 2: send after the LOADED line
import numpy as np
lm = slicer.app.layoutManager()
levels = {}                 # such as {'Red': ('Axial', 8.0), 'Yellow': ('Axial', 16.0)}: orientation and position in mm of each view (None keeps the position); {} changes none
oblique_view = None         # 'Red' to reformat that view to an oblique plane, None for no oblique plane
oblique_normal = (1.0, 1.0, 0.0)        # normal of the oblique plane (R, A, S)
oblique_point = (0.0, 0.0, 0.0)         # RAS point that the oblique plane passes through
step_view = None            # 'Red' to set the scroll step of that view, None to leave the steps
step_mm = 5.0               # prescribed slice spacing in mm
for name, (orientation, position) in levels.items():
    lm.sliceWidget(name).mrmlSliceNode().SetOrientation(orientation)     # 'Axial', 'Sagittal' or 'Coronal'
    if position is not None:
        lm.sliceWidget(name).sliceLogic().SetSliceOffset(position)       # S for Axial, R for Sagittal, A for Coronal
if oblique_view:
    n = np.array(oblique_normal, float)
    n = n / np.linalg.norm(n)
    helper = np.array([0.0, 0.0, 1.0]) if abs(n[2]) < 0.9 else np.array([0.0, 1.0, 0.0])
    t = np.cross(helper, n)
    t = t / np.linalg.norm(t)
    p = oblique_point
    lm.sliceWidget(oblique_view).mrmlSliceNode().SetSliceToRASByNTP(n[0], n[1], n[2], t[0], t[1], t[2], p[0], p[1], p[2], 0)
if step_view:
    sn = lm.sliceWidget(step_view).mrmlSliceNode()
    sn.SetSliceSpacingModeToPrescribed()
    sn.SetPrescribedSliceSpacing(1.0, 1.0, step_mm)       # the third number is the step between slices
for name in ['Red', 'Yellow', 'Green']:
    sn = lm.sliceWidget(name).mrmlSliceNode()
    m = sn.GetSliceToRAS()
    print('DONE', name, sn.GetOrientation(), 'offset', round(lm.sliceWidget(name).sliceLogic().GetSliceOffset(), 2),
          'normal', [round(m.GetElement(i, 2), 3) for i in range(3)], 'prescribed step', sn.GetSliceSpacingMode() == sn.PrescribedSliceSpacingMode, sn.GetPrescribedSliceSpacing()[2])
```

When the `DONE` lines show the wanted orientation, offset, normal or step the task is finished: reply.

These do NOT exist: `sn.SetSliceNormal`, `sn.SetNormal`, `sn.SetSliceSpacing`, `sn.SetSliceStep`, `sn.SetSliceOffset` (it is on `sliceLogic()`).
