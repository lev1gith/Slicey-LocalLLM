---
description: Use when the user wants segments made from a per-voxel condition on a volume, such as an intensity range (threshold) or a geometric rule in RAS like distance from a point or lying inside a box
category: segment
sources: 12, esc-0013
---
Use two scripts. The first script runs only once. It loads the volume with `slicer.util.loadVolume(path)`, calls `SetName`, and prints the node ID. The second script does all the other work, and running it again must be safe. It gets the volume with `slicer.util.getNode('MyVolume')`, deletes any older segmentation with the same name, and then creates the segments. If the second script fails, fix it and run only that script again. Do not load the file a second time.

Each script needs its own `import numpy as np` and must read the array itself. Convert every mask to `uint8`. A boolean mask fails with `Could not find a suitable VTK type for bool`. Write each mask with `slicer.util.updateSegmentBinaryLabelmapFromArray(mask, segNode, segId, volumeNode)`. Limits include their end values (`<=`, `>=`) unless the user says otherwise. Keep all segments in a single segmentation node.

**Geometric conditions (distance to a RAS point, box, half-space).** The array from `arrayFromVolume` has axes in **(k, j, i)** order. Compute each voxel's RAS center from the volume's matrix, `vol.GetIJKToRASMatrix(m)`. Axes may be flipped (negative direction entries), and the origin can be anywhere. Do NOT use `index * spacing` for positions. Do NOT use differences of `GetRASBounds` as spacing.

These do NOT exist: `slicer.modules.volumes.logic().SetReferenceImageGeometryParameterFromVolumeNode`, `slicer.util.setReferenceImageGeometryFromVolumeNode`, `logic.updateSegmentBinaryLabelmapFromArray`, `slicer.util.addSegmentation`. `SetBinaryLabelmapToSegment` does not take a numpy array.

```python
import numpy as np, vtk
vol = slicer.util.getNode('MyVolume')
for old in slicer.util.getNodesByClass('vtkMRMLSegmentationNode'):
    if old.GetName() == 'MySegmentation':
        slicer.mrmlScene.RemoveNode(old)
arr = slicer.util.arrayFromVolume(vol)
print(arr.shape, float(arr.min()), float(arr.max()))
m = vtk.vtkMatrix4x4()
vol.GetIJKToRASMatrix(m)
M = slicer.util.arrayFromVTKMatrix(m)
k, j, i = np.meshgrid(*[np.arange(n) for n in arr.shape], indexing='ij')
ijk = np.stack([i.ravel(), j.ravel(), k.ravel()]).astype(float)
ras = ((M[:3, :3] @ ijk).T + M[:3, 3]).reshape(arr.shape + (3,))
seg = slicer.mrmlScene.AddNewNodeByClass('vtkMRMLSegmentationNode', 'MySegmentation')
seg.CreateDefaultDisplayNodes()
seg.SetReferenceImageGeometryParameterFromVolumeNode(vol)
s = seg.GetSegmentation()
masks = {
    'MySegmentA': (arr >= 10) & (arr <= 90),
    'MySphere': np.linalg.norm(ras - np.array([10.0, 5.0, -3.0]), axis=-1) <= 6.0,
    # box: (ras[..., 0] >= x0) & (ras[..., 0] <= x1) & ...
}
for name, mk in masks.items():
    sid = s.AddEmptySegment(name, name)
    mask = mk.astype(np.uint8)
    slicer.util.updateSegmentBinaryLabelmapFromArray(mask, seg, sid, vol)
    back = slicer.util.arrayFromSegmentBinaryLabelmap(seg, sid, vol)
    print(name, int(mask.sum()), int(back.sum()))
print(M)
print([n.GetName() for n in slicer.util.getNodesByClass('vtkMRMLScalarVolumeNode')])
```

Before replying, check the printed output. Each read-back count must match its mask sum and be greater than zero. The segment names must be the ones the user asked for. The volume list should contain the volume only once. If a threshold segment is empty, the range is probably outside the printed min and max. If a point-based segment is empty, check that the point lies inside `vol.GetRASBounds(b)`.
