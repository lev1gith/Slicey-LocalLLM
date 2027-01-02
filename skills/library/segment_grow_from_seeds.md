---
description: Use when the user wants seeds grown into full segments with the Segment Editor effect "Grow from seeds" (seed segments grow on an image until every segment fills its structure), also when the seed segments must be made first or a seed segment such as the background is deleted afterwards
category: segment
sources: 147, 148, 149, 150, 151, 171, 301
---
"Grow from seeds" needs the image as source volume and at least two seed segments in one segmentation. Load the image and the seed segmentation in a first script of its own (see the rules), then send this script once:

```python
# script 2: send after the LOADED line; change only the two names
vol = slicer.util.getNode('MyVolume')
seg = slicer.util.getNode('MySeeds')
w = slicer.qMRMLSegmentEditorWidget()
w.setMRMLScene(slicer.mrmlScene)
en = slicer.mrmlScene.AddNewNodeByClass('vtkMRMLSegmentEditorNode')
w.setMRMLSegmentEditorNode(en)
w.setSegmentationNode(seg)
w.setSourceVolumeNode(vol)
w.setActiveEffectByName('Grow from seeds')
e = w.activeEffect()
e.self().onPreview()
e.self().onApply()
w.setActiveEffect(None)
slicer.mrmlScene.RemoveNode(en)
mm3 = vol.GetSpacing()[0] * vol.GetSpacing()[1] * vol.GetSpacing()[2]
for sid in seg.GetSegmentation().GetSegmentIDs():
    n = int((slicer.util.arrayFromSegmentBinaryLabelmap(seg, sid, vol) > 0).sum())
    name = seg.GetSegmentation().GetSegment(sid).GetName()
    print('GROWN', name, n, 'voxels', n * mm3 / 1000.0, 'cm3')
    if name == 'none':                 # put a segment name here instead of none only if its volume must be written to a file
        with open(r'C:\data\out\volume.txt', 'w') as f:
            f.write(str(n * mm3 / 1000.0))      # volume in cm3; n * mm3 is mm3
print('DONE grow from seeds')
```

The effect grows all segments at once; there is no loop over segments and every line of script 2 is needed. When `DONE` is printed the segments are grown: never run it again. Whatever else the user asked for goes into one more short script, for example:

```python
seg = slicer.util.getNode('MySeeds')
vol = slicer.util.getNode('MyVolume')
delete_segment = None      # 'MyBackground': delete this segment after growing; None if not asked
save_path = None           # r'C:\data\out\grown.seg.nrrd': save the segmentation to this file; None if the user did not ask to save
labelmap_name = None       # 'MyLabels': export to a label map volume with this name; None if not asked
if delete_segment:
    seg.GetSegmentation().RemoveSegment(seg.GetSegmentation().GetSegmentIdBySegmentName(delete_segment))
if save_path:
    print('SAVED', slicer.util.saveNode(seg, save_path))
if labelmap_name:
    lab = slicer.mrmlScene.AddNewNodeByClass('vtkMRMLLabelMapVolumeNode', labelmap_name)
    slicer.modules.segmentations.logic().ExportVisibleSegmentsToLabelmapNode(seg, lab, vol)
print('DONE segments now', [seg.GetSegmentation().GetSegment(i).GetName() for i in seg.GetSegmentation().GetSegmentIDs()])
```

Set only the variables that were asked for; never save to a file unless the user asks. If the seeds do not exist yet, script 1 loads the volume and creates them, then script 2 above grows them:

```python
# script 1 when seeds must be created: one small sphere per seed, each with its own name
import vtk, numpy as np
vol = slicer.util.loadVolume(r'C:\data\ct.nrrd')
vol.SetName('MyVolume')
seg = slicer.mrmlScene.AddNewNodeByClass('vtkMRMLSegmentationNode', 'MySeeds')
seg.CreateDefaultDisplayNodes()
seg.SetReferenceImageGeometryParameterFromVolumeNode(vol)
m = vtk.vtkMatrix4x4()
vol.GetIJKToRASMatrix(m)
k, j, i = np.indices(slicer.util.arrayFromVolume(vol).shape)
ras = np.stack([i, j, k, np.ones_like(i)], -1) @ slicer.util.arrayFromVTKMatrix(m).T
for name, center in [('SeedA', (10.0, 0.0, 0.0)), ('SeedB', (-10.0, 5.0, 0.0))]:      # (segment name, RAS center) of every seed
    mask = (np.linalg.norm(ras[..., :3] - np.array(center), axis=-1) <= 2.0).astype(np.uint8)    # radius 2 mm
    slicer.util.updateSegmentBinaryLabelmapFromArray(mask, seg, seg.GetSegmentation().AddEmptySegment(name, name), vol)
print('LOADED', vol.GetName(), 'CREATED', seg.GetName(), [seg.GetSegmentation().GetSegment(x).GetName() for x in seg.GetSegmentation().GetSegmentIDs()])
```

These do NOT exist: `slicer.modules.segmenteditor.logic().GrowFromSeeds`, `e.apply()`, `e.self().apply()`, `w.setMasterVolumeNode`, `slicer.util.growFromSeeds`. Without `setSourceVolumeNode` the effect fails and opens an error window that blocks Slicer until someone closes it.
