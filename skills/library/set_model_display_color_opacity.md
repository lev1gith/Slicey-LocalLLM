---
description: Use when the user wants the color, opacity, visibility or representation (wireframe, points, surface, mesh edges) of a model changed, the model shown in the slice views (slice intersection, line thickness), or hidden in the 3D view only
category: view
sources: 32, 94, 108, 109, 118
---
Color, opacity and visibility live on the **display node**, which you get with `node.GetDisplayNode()`. The model node itself has no `SetColor` or `SetOpacity`. On the display node, call `SetColor(r, g, b)` with floats from 0 to 1 (never 0–255), `SetOpacity(value)` with a value from 0 to 1, and `SetVisibility(True)`.

Wireframe, points or surface is the display node's representation: `d.SetRepresentation(slicer.vtkMRMLDisplayNode.WireframeRepresentation)` (also `PointsRepresentation`, `SurfaceRepresentation`); `d.SetEdgeVisibility(True)` draws the edges on top of the surface. There is no `SetWireframeMode`, `SetWireframe` or `SetShowMode` for this.

These do NOT exist: `slicer.util.setNodeDisplayColor`, `slicer.util.setNodeOpacity`, `slicer.util.displayColor`, `slicer.util.setNodeName`, `slicer.util.getNodeByLabel`, `slicer.util.loadFile`, `node.SetNodeColor`, `node.GetActor()`, `scene.GetModelItems()`. Don't open a model file as text with `read_text_file`; load it with `slicer.util.loadModel(r'C:\data\file.stl')`.

```python
# script 1: only put the nodes in the scene
modelNode = slicer.util.loadModel(r'C:\data\file.stl')
modelNode.SetName('MyModel')
print('LOADED', modelNode.GetName(), modelNode.GetID())
```

```python
# script 2: send after the LOADED line; after an error fix and resend only this script
modelNode = slicer.util.getNode('MyModel')
d = modelNode.GetDisplayNode()
d.SetColor(1.0, 0.5, 0.0)              # only if a color is asked for
d.SetOpacity(0.5)                      # only if an opacity is asked for
d.SetVisibility(True)
# d.SetRepresentation(slicer.vtkMRMLDisplayNode.WireframeRepresentation)   # only for a wireframe display
# d.SetEdgeVisibility(True)              # only to show the mesh edges on the surface
show_in_slice_views = False             # True if the model must be shown / stay visible in the slice views
hide_in_3d = False                      # True if the model must be hidden in the 3D view only
if show_in_slice_views:
    d.SetVisibility2D(True)
    d.SetSliceIntersectionThickness(1)  # line thickness of the slice intersection
if hide_in_3d:
    d.SetVisibility3D(False)            # SetVisibility stays True
print(modelNode.GetID(), modelNode.GetName(), d.GetColor(), d.GetOpacity(), 'representation', d.GetRepresentation(),
      modelNode.GetPolyData().GetNumberOfPoints(),
      len([n for n in slicer.util.getNodesByClass('vtkMRMLModelNode') if n.GetName() == 'MyModel']))
```

Before replying, confirm the printed color and opacity are what the user asked for and that exactly one model has that name.
