---
description: Use when the user wants the dual 3D layout (two 3D views side by side) and something different in each 3D view: a model, segmentation or volume rendering shown in the first 3D view only or in the second 3D view only, or the background of the second 3D view changed (white, black) while the first 3D view is left as it is
category: view
sources: 198, 211, 224
---
The two 3D views of the dual 3D layout are addressed by name: `'View1'` is the first (left) 3D view and `'View2'` the second (right) one. A node is limited to one view with `SetViewNodeIDs` of its display node. If files must be loaded, load them in a first script of its own, then send this complete script:

```python
# script 2: send after the LOADED line (or as the only script when nothing is loaded)
lm = slicer.app.layoutManager()
lm.setLayout(slicer.vtkMRMLLayoutNode.SlicerLayoutDual3DView)
slicer.app.processEvents()
first_view_only = []        # names of the nodes shown in the first 3D view only, such as ['MySegmentation']; [] for none
second_view_only = []       # names of the nodes shown in the second 3D view only, such as ['MyModel']; [] for none
background = {}             # such as {'View2': (1, 1, 1)} for a white background of the second 3D view; {} changes no background
slice_views = ['vtkMRMLSliceNodeRed', 'vtkMRMLSliceNodeYellow', 'vtkMRMLSliceNodeGreen']
done = []
for view_name, names in [('View1', first_view_only), ('View2', second_view_only)]:
    view = lm.threeDWidget(view_name).mrmlViewNode()
    for node_name in names:
        node = slicer.util.getNode(node_name)
        if node.IsA('vtkMRMLSegmentationNode'):
            node.CreateClosedSurfaceRepresentation()          # a segmentation shows nothing in 3D without this
            d = node.GetDisplayNode()
            d.SetVisibility3D(True)
        elif node.IsA('vtkMRMLVolumeNode'):                   # a volume is shown in 3D with volume rendering
            d = slicer.modules.volumerendering.logic().CreateDefaultVolumeRenderingNodes(node)
        else:                                                 # model or markups
            d = node.GetDisplayNode()
        d.SetVisibility(True)
        d.SetViewNodeIDs([view.GetID()] + slice_views)        # this 3D view only; the slice views stay as they are
        done.append((node_name, view_name, d.GetViewNodeIDs()))
for view_name, color in background.items():
    view = lm.threeDWidget(view_name).mrmlViewNode()
    view.SetBackgroundColor(color[0], color[1], color[2])     # top color
    view.SetBackgroundColor2(color[0], color[1], color[2])    # bottom color
print('DONE layout', lm.layout, 'shown', done, 'backgrounds',
      [(n, lm.threeDWidget(n).mrmlViewNode().GetBackgroundColor()) for n in ['View1', 'View2']])
```

When `DONE` shows the wanted views and colors the task is finished: reply.

- A volume named in `first_view_only` or `second_view_only` gets a volume rendering in that view; do not enable volume rendering in another script.
- These do NOT exist: `lm.threeDWidget(1).setBackgroundColor`, `node.SetViewNodeIDs` (it is on the display node), `slicer.vtkMRMLLayoutNode.SlicerLayoutDual3D`, `lm.threeDView('View2')`. Do not use `lm.threeDWidget(0)` or `lm.threeDWidget(1)`: the index is not the order of the views.
