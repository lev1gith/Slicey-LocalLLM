---
description: Use when the user wants a picture (screenshot, image file, png) saved of the whole view layout with all views together (the four-up layout in one picture), or one picture of each slice view on its own (Red, Yellow and Green to separate files), or of the 3D view
category: export
sources: 240, 241
---
Pictures are saved with the `ScreenCapture` module logic: `captureImageFromView(view, path)` saves one view, and with `None` as the view it saves the whole view layout. Load the volume in a first script of its own, then send this complete script with the switches set:

```python
# script 2: send after the LOADED line
import os
import ScreenCapture
lm = slicer.app.layoutManager()
layout = 'CHOOSE'            # replace CHOOSE: the layout the user asked for ('SlicerLayoutFourUpView' for four-up, 'SlicerLayoutConventionalView', 'SlicerLayoutOneUp3DView', 'SlicerLayoutOneUpRedSliceView'); None (no quotes) ONLY when the user names no layout
whole_layout_picture = None  # file path such as r'C:\data\out\layout.png' for one picture of all views together; None if not asked
view_pictures = {}           # one picture per view, such as {'Red': r'C:\data\out\red.png', 'Yellow': r'C:\data\out\yellow.png'}; 'View1' is the 3D view; {} if not asked
if layout:
    lm.setLayout(getattr(slicer.vtkMRMLLayoutNode, layout))
slicer.app.processEvents()
slicer.util.forceRenderAllViews()
cap = ScreenCapture.ScreenCaptureLogic()
saved = []
if whole_layout_picture:
    cap.captureImageFromView(None, whole_layout_picture)          # None = the whole layout
    saved.append(whole_layout_picture)
for name, path in view_pictures.items():
    if name in ['Red', 'Yellow', 'Green']:
        v = lm.sliceWidget(name).sliceView()
    else:
        v = lm.threeDWidget(name).threeDView()
    v.forceRender()
    cap.captureImageFromView(v, path)
    saved.append(path)
print('DONE layout', lm.layout, [(p, os.path.exists(p), os.path.getsize(p) if os.path.exists(p) else 0) for p in saved])
```

When `DONE` shows every file with `True` and a size above zero the task is finished: reply. Write each path exactly as the user gave it.

These do NOT exist: `slicer.util.saveScreenshot`, `slicer.util.captureLayout`, `lm.saveScreenshot`, `lm.grab`, `cap.captureLayout`, `cap.captureImageFromLayout`, `cap.captureAllViews`, `slicer.util.mainWindow().saveScreenshot`, `ScreenCapture.captureImageFromView` without `ScreenCaptureLogic()`.
