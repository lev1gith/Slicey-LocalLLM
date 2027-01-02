---
description: Use when the user wants the resulting transform of an image registration applied to a segmentation that was drawn on the moving image, and then the Dice coefficient after registration between a segment at its registered position and the reference segment
category: transform
sources: 264
---
Load the two images and the two segmentations in a first script of its own (`slicer.util.loadVolume(path)`, `slicer.util.loadSegmentation(path)`, `SetName`, print `LOADED`). Then send this script once; change only the names and the path. It takes a few seconds.

```python
# script 2: send after the LOADED line
import vtk, numpy as np
fixed = slicer.util.getNode('MyFixed')                    # the image that stays in place
moving = slicer.util.getNode('MyMoving')                  # the image that is registered to it
reference_seg = slicer.util.getNode('MyReferenceSeg')     # drawn on the fixed image; it is not moved
moved_seg = slicer.util.getNode('MyMovedSeg')             # drawn on the moving image; gets the registration transform
segment_name = 'MySegment'
result_path = r'C:\data\out\dice_result.txt'

t = slicer.mrmlScene.AddNewNodeByClass('vtkMRMLLinearTransformNode', 'MyRegistration')
p = {}
p['fixedVolume'] = fixed.GetID()
p['movingVolume'] = moving.GetID()
p['linearTransform'] = t.GetID()
p['useRigid'] = True
p['initializeTransformMode'] = 'useGeometryAlign'
p['samplingPercentage'] = 0.2
cli = slicer.cli.runSync(slicer.modules.brainsfit, None, p)
print('STATUS', cli.GetStatusString(), cli.GetErrorText()[-300:])
slicer.mrmlScene.RemoveNode(cli)
moving.SetAndObserveTransformNodeID(t.GetID())
moved_seg.SetAndObserveTransformNodeID(t.GetID())         # the segmentation is now at its registered position

def mask(seg):               # voxels of the segment on the grid of the fixed image, at the position the segmentation has in the scene
    labelmap = slicer.mrmlScene.AddNewNodeByClass('vtkMRMLLabelMapVolumeNode')
    ids = vtk.vtkStringArray()
    ids.InsertNextValue(seg.GetSegmentation().GetSegmentIdBySegmentName(segment_name))
    slicer.modules.segmentations.logic().ExportSegmentsToLabelmapNode(seg, ids, labelmap, fixed)
    a = slicer.util.arrayFromVolume(labelmap) > 0
    slicer.mrmlScene.RemoveNode(labelmap)
    return a

a = mask(reference_seg)
b = mask(moved_seg)
dice = float(2.0 * (a & b).sum() / (a.sum() + b.sum()))
with open(result_path, 'w') as f:
    f.write(str(dice))
print('DONE', t.GetName(), 'Dice of', segment_name, dice, 'voxels', int(a.sum()), int(b.sum()))
```

When `DONE` is printed the registration is applied and the file is written: reply with the Dice value; never run the script twice. Do not harden and do not put the reference segmentation or the fixed image under the transform.

These do NOT exist: `slicer.modules.brainsfit.logic().Register`, `slicer.util.arrayFromSegment`, `seg.GetSegmentByName`, `slicer.modules.segmentations.logic().ComputeDice`.
