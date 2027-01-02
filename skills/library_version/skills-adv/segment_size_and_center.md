---
description: Use when the user wants the center (centroid, middle) of a segment, a markup point or a line placed at segment centers, the distance between segment centers, or wants to know which segment is the smaller, smallest, bigger or largest one
category: measure
sources: 88, 180, 192
---
`seg.GetSegmentCenterRAS(segmentId)` returns the center of a segment in RAS millimeters. It is a method of the segmentation **node** (`seg`), not of `seg.GetSegmentation()`. To compare segment sizes, count voxels per segment in one exported label array. A segmentation loaded from a label map file has segments named `Segment_1`, `Segment_2`, ...; always print the names instead of guessing them.

```python
# script 2: send after the LOADED line of the loading script
import numpy as np
seg = slicer.util.getNode('MySegmentation')
s = seg.GetSegmentation()
ids = [s.GetNthSegmentID(i) for i in range(s.GetNumberOfSegments())]
tmp = slicer.mrmlScene.AddNewNodeByClass('vtkMRMLLabelMapVolumeNode', 'TempLabels')
slicer.modules.segmentations.logic().ExportAllSegmentsToLabelmapNode(seg, tmp, slicer.vtkSegmentation.EXTENT_REFERENCE_GEOMETRY)
arr = slicer.util.arrayFromVolume(tmp)
counts = [int((arr == i + 1).sum()) for i in range(len(ids))]   # voxels of each segment, in order
slicer.mrmlScene.RemoveNode(tmp)
pick = ids[int(np.argmin(counts))]       # smallest; np.argmax for the largest; or the id of a named segment
center = seg.GetSegmentCenterRAS(pick)
pts = slicer.mrmlScene.AddNewNodeByClass('vtkMRMLMarkupsFiducialNode', 'MyCenterPoint')   # use the point name the user gave
pts.AddControlPoint(center)
print('DONE', pts.GetName(), [s.GetSegment(i).GetName() for i in ids], counts, 'picked', s.GetSegment(pick).GetName(), 'center', center)
```

When `DONE` is printed the point exists at the printed center: reply and do not run it again. If only numbers or a name are wanted in a file, leave out the two `pts` lines and write them: `with open(path, 'w') as f:` and on the next line `f.write(str(center[0]) + ', ' + str(center[1]) + ', ' + str(center[2]))` or `f.write(s.GetSegment(pick).GetName())`.

Line between two segment centers and its length (a script after the loading script):

```python
seg = slicer.util.getNode('MySegmentation')
s = seg.GetSegmentation()
line = slicer.mrmlScene.AddNewNodeByClass('vtkMRMLMarkupsLineNode', 'MyLine')
line.AddControlPoint(seg.GetSegmentCenterRAS(s.GetSegmentIdBySegmentName('MySegmentA')))
line.AddControlPoint(seg.GetSegmentCenterRAS(s.GetSegmentIdBySegmentName('MySegmentB')))
length = line.GetMeasurement('length').GetValue()
with open(r'C:\data\out\result.txt', 'w') as f:
    f.write(str(length))
print('DONE line length', length)
```

Load the file in a first script that only loads and prints `LOADED`; loading again adds a duplicate segmentation.

These do NOT exist: `s.GetSegmentCenterRAS(id)` (call it on the node), `s.GetSegmentID(i)`, `s.GetSegmentName(id)`, `s.GetVolume(id)`, `s.GetSegmentCenter(id)`, `segment.GetCenter()`.
