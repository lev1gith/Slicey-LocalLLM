---
description: Use when the user wants a transform visualized (shown as a grid, glyphs or contours in the slice views or 3D view, with a region), or converted to a displacement field volume (vector field) on the grid of a volume
category: transform
sources: 120, 140
---
Create the transform first (recipe `transform_create_apply_harden`) and load the volume in the loading script. Then:

**Show the transform:**

```python
t = slicer.util.getNode('MyTransform')
vol = slicer.util.getNode('MyVolume')
t.CreateDefaultDisplayNodes()
d = t.GetDisplayNode()
d.SetVisualizationMode(slicer.vtkMRMLTransformDisplayNode.VIS_MODE_GRID)    # also VIS_MODE_GLYPH, VIS_MODE_CONTOUR
d.SetAndObserveRegionNode(vol)        # the region where it is drawn
d.SetVisibility(True)
d.SetVisibility2D(True)               # slice views; d.SetVisibility3D(True) for the 3D view
print('DONE', t.GetName(), 'mode', d.GetVisualizationMode(), 'region', d.GetRegionNode().GetName(), 'visible', d.GetVisibility(), d.GetVisibility2D())
```

**Displacement field volume:**

```python
t = slicer.util.getNode('MyTransform')
vol = slicer.util.getNode('MyVolume')
field = slicer.modules.transforms.logic().CreateDisplacementVolumeFromTransform(t, vol, False)
field.SetName('MyField')
print('DONE', field.GetName(), field.GetClassName(), field.GetImageData().GetDimensions(), field.GetImageData().GetNumberOfScalarComponents(), 'components')
```

When `DONE` is printed the task is finished: reply and do not run it again. These do NOT exist: `t.SetVisualizationMode`, `t.SetVisibility`, `slicer.util.transformToDisplacementField`, `t.CreateDisplacementField`.
