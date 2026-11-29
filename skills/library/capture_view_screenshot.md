---
description: Use when the user wants a volume shown in a slice view (Red, Yellow, Green) or the 3D view and that view saved as an image file
category: export
sources: 40
---
Get the view from the layout manager. Set the volume as the background layer through the slice composite node, then fit the view. Force a render and save the image with the `ScreenCapture` module logic. Slice views are named `"Red"`, `"Yellow"` and `"Green"`. The 3D view is `lm.threeDWidget(0).threeDView()`.

These do NOT exist: `slicer.util.saveScreenshot`, `slicer.util.saveImage`, `slicer.util.getAllWidgets`, `slicer.vtkMRMLScene.GetActiveSlice`, `slicer.SliceWidget`, `vtkMRMLSliceActor`. Don't remove the volume from the scene to put it in a view. Saving the volume as NRRD is not a screenshot.

```python
import os, ScreenCapture
lm = slicer.app.layoutManager()
w = lm.sliceWidget("Red")
comp = w.sliceLogic().GetSliceCompositeNode()
comp.SetBackgroundVolumeID(volumeNode.GetID())
w.sliceLogic().FitSliceToAll()
slicer.app.processEvents()
w.sliceView().forceRender()
ScreenCapture.ScreenCaptureLogic().captureImageFromView(w.sliceView(), outPath)
print(comp.GetBackgroundVolumeID(), os.path.exists(outPath),
      os.path.getsize(outPath) if os.path.exists(outPath) else 0)
```

Before replying, confirm the background ID matches the volume's ID and the image file exists with a size above zero.
