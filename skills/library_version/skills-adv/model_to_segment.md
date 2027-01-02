---
description: Use when the user wants a model or surface (for example an STL file) imported, converted or added into a segmentation as a segment
category: segment
sources: 78
---
`ImportModelToSegmentationNode` adds the model as one new segment. The segment gets the model's name, so rename it afterwards if the user gave a segment name.

```python
# script 1: only put the nodes in the scene
model = slicer.util.loadModel(r'C:\data\surface.stl')
model.SetName('MyModel')
seg = slicer.mrmlScene.AddNewNodeByClass('vtkMRMLSegmentationNode', 'MySegmentation')
seg.CreateDefaultDisplayNodes()
print('LOADED', model.GetName(), model.GetID(), 'CREATED', seg.GetName(), seg.GetID())
```

```python
# script 2: send after the LOADED line; after an error fix and resend only this script
model = slicer.util.getNode('MyModel')
seg = slicer.util.getNode('MySegmentation')
s = seg.GetSegmentation()
if s.GetNumberOfSegments() == 0:         # import only once
    slicer.modules.segmentations.logic().ImportModelToSegmentationNode(model, seg)
s.GetNthSegment(0).SetName('MySegment')
print('DONE', seg.GetName(), [s.GetNthSegment(i).GetName() for i in range(s.GetNumberOfSegments())])
```

When `DONE` shows the one segment with its name, the import is finished. If the user also wants the segment's volume or statistics in a table, do that next in one more script with the Segment Statistics recipe; the segmentation needs no source volume for a volume measurement.
