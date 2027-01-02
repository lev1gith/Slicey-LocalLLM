---
description: Use when the user wants the points of a markups point list drawn differently: glyph type (StarBurst2D, Sphere3D spheres, Cross2D, Circle2D ...), a relative glyph scale in percent of the view size, an absolute glyph size in mm that does not change when zooming, or the 2D projection of the points onto the slice views turned on with a projection opacity
category: view
sources: 225, 226, 231
---
The glyph and the projection are settings of the display node of the point list, `node.GetDisplayNode()`. There is no node named `MarkupsDisplay`. Load the file in a first script of its own, then send this complete script with the switches set:

```python
# script 1: only put the nodes in the scene
node = slicer.util.loadMarkups(r'C:\data\points.mrk.json')
node.SetName('MyPoints')
print('LOADED', node.GetName(), node.GetID(), node.GetNumberOfControlPoints(), 'points')
```

```python
# script 2: send after the LOADED line
node = slicer.util.getNode('MyPoints')
d = node.GetDisplayNode()
glyph_type = None            # 'StarBurst2D', 'Sphere3D', 'Cross2D', 'Circle2D', 'Diamond2D', 'Square2D', 'Triangle2D' ...; None leaves it
relative_scale = None        # glyph scale in percent of the view size, such as 4.0; None if not asked
absolute_size_mm = None      # absolute glyph size in mm, the same at every zoom, such as 3.0; None if not asked
projection_opacity = None    # such as 0.4 to turn on the 2D projection onto the slice views with this opacity; None leaves it
if glyph_type:
    d.SetGlyphTypeFromString(glyph_type)
if relative_scale is not None:
    d.SetUseGlyphScale(True)             # size relative to the view
    d.SetGlyphScale(relative_scale)
if absolute_size_mm is not None:
    d.SetUseGlyphScale(False)            # absolute size
    d.SetGlyphSize(absolute_size_mm)
if projection_opacity is not None:
    d.SetSliceProjection(True)
    d.SetSliceProjectionOpacity(projection_opacity)
print('DONE', node.GetName(), 'glyph', d.GetGlyphTypeAsString(), 'relative', d.GetUseGlyphScale(), 'scale', d.GetGlyphScale(),
      'size mm', d.GetGlyphSize(), 'projection', d.GetSliceProjection(), d.GetSliceProjectionOpacity())
```

When `DONE` shows the wanted values the task is finished: reply.

These do NOT exist: `slicer.util.getNode('MarkupsDisplay')`, `slicer.util.getNode('vtkMRMLMarkupsDisplayNode')`, `d.SetAbsoluteSize`, `d.SetPointShapeToSphere`, `d.SetGlyphTypeToSphere`, `d.SetGlyphType('Sphere3D')` with a string, `d.SetPointSize`, `d.SetProjectionOpacity`, `d.SetSliceProjectionVisibility`, `d.SetProjection2D`.
