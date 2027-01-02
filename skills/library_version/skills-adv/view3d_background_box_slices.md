---
description: Use when the user wants the 3D view changed: background color (black, white, gradient), bounding box, axis labels (R A S letters), the slice planes (red, yellow, green) shown or hidden in the 3D view, the view direction (look from the front, anterior, left, top ...), or orthographic (parallel) projection
category: view
sources: 89, 90, 92, 98, 99
---
3D view settings are on the view node, and "show a slice in 3D" is a setting of each slice node. Nothing here needs volume rendering.

```python
import ctk
lm = slicer.app.layoutManager()
view = lm.threeDWidget(0).mrmlViewNode()
view.SetBackgroundColor(0.2, 0.2, 0.2)    # top color, floats 0..1
view.SetBackgroundColor2(0.2, 0.2, 0.2)   # bottom color; same as the top for a solid background
view.SetBoxVisible(False)                 # the bounding box
view.SetAxisLabelsVisible(False)          # the R A S letters
view.SetRenderMode(slicer.vtkMRMLViewNode.Orthographic)   # orthographic (parallel) projection; Perspective is the default
lm.threeDWidget(0).threeDView().lookFromAxis(ctk.ctkAxesWidget.Anterior)   # look from the front; also Posterior, Left, Right, Superior, Inferior
for name in ['Red', 'Yellow', 'Green']:
    lm.sliceWidget(name).mrmlSliceNode().SetSliceVisible(True)   # show this slice plane in the 3D view
print('DONE background', view.GetBackgroundColor(), view.GetBackgroundColor2(), 'box', view.GetBoxVisible(),
      'labels', view.GetAxisLabelsVisible(), 'slices in 3D', [lm.sliceWidget(n).mrmlSliceNode().GetSliceVisible() for n in ['Red', 'Yellow', 'Green']])
```

Keep only the lines the request needs. When `DONE` shows the wanted values the task is finished: reply. If a volume was loaded in a first script, the slice views already show it.

These do NOT exist: `view.SetOrthographic`, `view.SetParallelProjection`, `threeDView().lookFrom`, `threeDView().setViewDirection`, `view.SetViewAxis`, `threeDView().GetDisplayNode()`, `threeDView().GetThreeDWidget()`, `vtk.vtkColor3D`, `lm.threeDWidget(0).setBackgroundColor`, `sliceWidget.setSliceVisible`, `slicer.util.setSliceVisibleIn3D`.
