---
description: Use when the user wants two volumes blended in the slice views (one as the background, the other as the foreground with a foreground opacity in percent), or a label map volume shown over a volume in the label layer with a label opacity, or drawn as outlines only instead of filled regions
category: view
sources: 201, 209
---
Each slice view has three layers on its composite node: background, foreground and label. Outline drawing of the label layer is a setting of the slice node. Load every file in a first script of its own (a label map with `slicer.util.loadLabelVolume(path)`), then send this complete script:

```python
# script 2: send after the LOADED line
lm = slicer.app.layoutManager()
background = slicer.util.getNode('MyVolume')
foreground = None           # slicer.util.getNode('MyOtherVolume') to blend a second volume over the background, None for no foreground
foreground_opacity = 0.5    # 25 % is 0.25
label = None                # slicer.util.getNode('MyLabels') to show a label map volume in the label layer, None for no label map
label_opacity = 1.0         # opacity of the label layer, such as 0.6
label_outline = False       # True draws the labels as outlines only, False draws filled regions
views = ['Red', 'Yellow', 'Green']      # only the views that were asked for
for name in views:
    comp = lm.sliceWidget(name).mrmlSliceCompositeNode()
    comp.SetBackgroundVolumeID(background.GetID())
    if foreground:
        comp.SetForegroundVolumeID(foreground.GetID())
        comp.SetForegroundOpacity(foreground_opacity)
    if label:
        comp.SetLabelVolumeID(label.GetID())
        comp.SetLabelOpacity(label_opacity)
        lm.sliceWidget(name).mrmlSliceNode().SetUseLabelOutline(label_outline)
    print('DONE', name, 'background', comp.GetBackgroundVolumeID(), 'foreground', comp.GetForegroundVolumeID(), comp.GetForegroundOpacity(),
          'label', comp.GetLabelVolumeID(), comp.GetLabelOpacity(), 'outline', lm.sliceWidget(name).mrmlSliceNode().GetUseLabelOutline())
```

When the `DONE` lines show the wanted volumes, opacity and outline the task is finished: reply.

These do NOT exist: `comp.SetLabelOutline`, `comp.SetUseLabelOutline` (it is on the slice node), `label.GetDisplayNode().SetOutline`, `d.SetSliceIntersectionVisibility` for a label map, `comp.SetOpacity`, `slicer.util.setSliceViewerLayers(labelOutline=...)`.
