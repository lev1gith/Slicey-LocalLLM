---
description: Use when the user wants to look inside a model with frontface culling or backface culling turned on or off, a model shown in the slice views as a projection of the whole model onto the slice plane instead of the intersection with the slice, or a model clipped (cut away) with the Red, Yellow or Green slice plane in the 3D view
category: view
sources: 218, 219, 236
---
All three are settings of the model's display node. Load the model in a first script of its own, then send this complete script with the switches set:

```python
# script 2: send after the LOADED line
model = slicer.util.getNode('MyModel')
d = model.GetDisplayNode()
frontface_culling = None        # True or False if the user asks for it; None leaves it
backface_culling = None         # True or False if the user asks for it; None leaves it
slice_projection = None         # True shows the whole model projected onto the slice views, False the usual intersection; None leaves it
clip_slice_views = []           # the slice planes that cut the model, such as ['Red']; [] for no clipping
clip_position = {}              # such as {'Red': ('Axial', 16.0)} to first put that slice view at orientation and position in mm; {} leaves the views
lm = slicer.app.layoutManager()
if frontface_culling is not None:
    d.SetFrontfaceCulling(frontface_culling)
if backface_culling is not None:
    d.SetBackfaceCulling(backface_culling)
if slice_projection is not None:
    d.SetVisibility2D(True)                       # show the model in the slice views
    if slice_projection:
        d.SetSliceDisplayModeToProjection()
    else:
        d.SetSliceDisplayModeToIntersection()
for name, (orientation, position) in clip_position.items():
    lm.sliceWidget(name).mrmlSliceNode().SetOrientation(orientation)
    lm.sliceWidget(name).sliceLogic().SetSliceOffset(position)
if clip_slice_views:
    clip = slicer.mrmlScene.AddNewNodeByClass('vtkMRMLClipNode', model.GetName() + ' clip')
    for name in clip_slice_views:
        clip.AddAndObserveClippingNodeID(lm.sliceWidget(name).mrmlSliceNode().GetID())
        clip.SetNthClippingNodeState(clip.GetNumberOfClippingNodes() - 1, clip.ClipPositiveSpace)   # ClipNegativeSpace removes the other half
    d.SetAndObserveClipNodeID(clip.GetID())
    d.SetClipping(True)
print('DONE', model.GetName(), 'frontface culling', d.GetFrontfaceCulling(), 'backface culling', d.GetBackfaceCulling(),
      'in slice views', d.GetVisibility2D(), d.GetSliceDisplayModeAsString(d.GetSliceDisplayMode()),
      'clipping', d.GetClipping(), clip_slice_views)
```

When `DONE` shows the wanted values the task is finished: reply.

These do NOT exist: `d.SetCulling`, `d.SetFrontFaceCulling`, `d.SetBackFaceCulling` (lower case `face`), `d.SetSliceProjection` for a model, `d.SetSliceDisplayMode('Projection')` with a string, `d.SetProjectionVisibility`, `model.SetClipping`, `d.SetClipNode`, `slicer.util.getNode('ClipNode')`, `sliceNode.SetClipping`.
