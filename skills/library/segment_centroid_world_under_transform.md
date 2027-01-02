---
description: Use when a segmentation is put under a linear transform (a transform that translates it, not hardened) and the user asks where the centroid of one of its segments is now in world coordinates
category: measure
sources: 356
---
Use these two scripts as they are; change only the path, the names, the translation and the file path. Segment Statistics gives `centroid_ras` in world coordinates, so a transform above the segmentation is already included.

```python
# script 1: only load
seg = slicer.util.loadSegmentation(r'C:\data\my.seg.nrrd')
seg.SetName('MySegmentation')
print('LOADED', seg.GetName(), [seg.GetSegmentation().GetSegment(i).GetName() for i in seg.GetSegmentation().GetSegmentIDs()])
```

```python
# script 2: send after the LOADED line
import vtk
import SegmentStatistics
seg = slicer.util.getNode('MySegmentation')
translation = [15.0, -10.0, 5.0]          # mm along R, A, S; None when the transform node exists already with its matrix
t = slicer.mrmlScene.GetFirstNodeByName('MyTransform') or slicer.mrmlScene.AddNewNodeByClass('vtkMRMLLinearTransformNode', 'MyTransform')
if translation:
    m = vtk.vtkMatrix4x4()
    m.SetElement(0, 3, translation[0])
    m.SetElement(1, 3, translation[1])
    m.SetElement(2, 3, translation[2])
    t.SetMatrixTransformToParent(m)
seg.SetAndObserveTransformNodeID(t.GetID())          # the segmentation is now under the transform (not hardened)
sid = seg.GetSegmentation().GetSegmentIdBySegmentName('MySegment')
logic = SegmentStatistics.SegmentStatisticsLogic()
pn = logic.getParameterNode()
pn.SetParameter('Segmentation', seg.GetID())
pn.SetParameter('LabelmapSegmentStatisticsPlugin.centroid_ras.enabled', 'True')
logic.computeStatistics()
c = logic.getStatistics()[(sid, 'LabelmapSegmentStatisticsPlugin.centroid_ras')]      # world coordinates
with open(r'C:\data\out\result.txt', 'w') as f:
    f.write(str(c[0]) + ' ' + str(c[1]) + ' ' + str(c[2]))
print('DONE', seg.GetName(), 'under', t.GetName(), 'world centroid R A S', c[0], c[1], c[2])
```

When `DONE` is printed the file is written: reply with the three numbers and do not run it again.

These do NOT exist: `seg.GetSegmentCentroid`, `s.GetSegmentCenterRAS` (it is on the node), `seg.SetAndObserveTransformNode`, `slicer.util.createTransform`.
