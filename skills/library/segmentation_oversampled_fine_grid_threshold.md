---
description: Use when the user wants a segmentation whose geometry is finer than its source volume: the volume's geometry oversampled by a factor (factor 2 gives 0.5 mm voxels instead of 1 mm), and a threshold segment added on that finer grid so that the segment's labelmap has the smaller spacing
category: segment
sources: 340
---
Use these two scripts as they are. Change only the path, the names, the factor and the threshold range; keep every other line.

```python
# script 1: only put the nodes in the scene
vol = slicer.util.loadVolume(r'C:\data\ct.nrrd')
vol.SetName('MyVolume')
seg = slicer.mrmlScene.AddNewNodeByClass('vtkMRMLSegmentationNode', 'MySegmentation')
seg.CreateDefaultDisplayNodes()
seg.SetReferenceImageGeometryParameterFromVolumeNode(vol)
print('LOADED', vol.GetName(), vol.GetID(), 'CREATED', seg.GetName(), seg.GetID())
```

```python
# script 2: send after the LOADED line; after an error fix and resend only this script
oversampling_factor = 2.0          # 2.0 halves the voxel size (1 mm becomes 0.5 mm)
segment_name = 'MySegment'
threshold_range = (300, 800)       # intensities of the segment, both limits included
vol = slicer.util.getNode('MyVolume')
seg = slicer.util.getNode('MySegmentation')
s = seg.GetSegmentation()
seg.SetReferenceImageGeometryParameterFromVolumeNode(vol)
geometry = slicer.vtkOrientedImageData()
slicer.vtkSegmentationConverter.DeserializeImageGeometry(s.GetConversionParameter('Reference image geometry'), geometry, False)
slicer.vtkCalculateOversamplingFactor.ApplyOversamplingOnImageGeometry(geometry, oversampling_factor)
s.SetConversionParameter('Reference image geometry', slicer.vtkSegmentationConverter.SerializeImageGeometry(geometry))
sid = s.GetSegmentIdBySegmentName(segment_name)
if not sid:
    sid = s.AddEmptySegment('', segment_name)
w = slicer.qMRMLSegmentEditorWidget()
w.setMRMLScene(slicer.mrmlScene)
en = slicer.mrmlScene.AddNewNodeByClass('vtkMRMLSegmentEditorNode')
w.setMRMLSegmentEditorNode(en)
w.setSegmentationNode(seg)
w.setSourceVolumeNode(vol)
w.setCurrentSegmentID(sid)
w.setActiveEffectByName('Threshold')
e = w.activeEffect()
e.setParameter('MinimumThreshold', str(threshold_range[0]))
e.setParameter('MaximumThreshold', str(threshold_range[1]))
e.self().onApply()
w.setActiveEffect(None)
slicer.mrmlScene.RemoveNode(en)
labelmap = slicer.vtkOrientedImageData()
seg.GetBinaryLabelmapRepresentation(sid, labelmap)
print('DONE', segment_name, 'labelmap spacing', labelmap.GetSpacing(), 'size', labelmap.GetDimensions(), 'volume spacing', vol.GetSpacing())
```

When the `DONE` line shows the smaller labelmap spacing the task is finished: reply with the printed values and do not run the script again. The result may also show a `TypeError ... UnitAwareProperty` text from Slicer's own widgets: that is harmless.

The segment must be made with the Threshold effect as above: writing a numpy array of the volume into the segment would put it back on the coarse grid of the volume. `seg.SetOversamplingFactor` and `s.SetSpacing` do NOT exist.
