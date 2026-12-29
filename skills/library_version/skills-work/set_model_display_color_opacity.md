---
description: Use when the user wants the color, opacity or visibility of a model (or another displayable node) changed
category: view
sources: 32
---
Color, opacity and visibility live on the **display node**, which you get with `node.GetDisplayNode()`. The model node itself has no `SetColor` or `SetOpacity`. On the display node, call `SetColor(r, g, b)` with floats from 0 to 1 (never 0–255), `SetOpacity(value)` with a value from 0 to 1, and `SetVisibility(True)`.

These do NOT exist: `slicer.util.setNodeDisplayColor`, `slicer.util.setNodeOpacity`, `slicer.util.displayColor`, `slicer.util.setNodeName`, `slicer.util.getNodeByLabel`, `slicer.util.loadFile`, `node.SetNodeColor`, `node.GetActor()`, `scene.GetModelItems()`. Don't open a model file as text with `read_text_file`; load it with `slicer.util.loadModel(r'C:\data\file.nrrd')`.

```python
# script 1: only put the nodes in the scene
modelNode = slicer.util.loadModel(r'C:\data\file.nrrd')
modelNode.SetName('MyModel')
print('LOADED', modelNode.GetName(), modelNode.GetID())
```

```python
# script 2: send after the LOADED line; after an error fix and resend only this script
modelNode = slicer.util.getNode('MyModel')
d = modelNode.GetDisplayNode()
d.SetColor(1.0, 0.5, 0.0)
d.SetOpacity(0.5)
d.SetVisibility(True)
print(modelNode.GetID(), modelNode.GetName(), d.GetColor(), d.GetOpacity(),
      modelNode.GetPolyData().GetNumberOfPoints(),
      len([n for n in slicer.util.getNodesByClass('vtkMRMLModelNode') if n.GetName() == 'MyModel']))
```

Before replying, confirm the printed color and opacity are what the user asked for and that exactly one model has that name.
