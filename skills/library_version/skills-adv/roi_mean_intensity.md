---
description: Use when the user wants an ROI markup (box, region of interest) created at a center with a size and the image intensity inside it measured: the mean (or minimum, maximum, standard deviation) intensity of the voxels of a volume whose centers are inside the ROI, written to a file; or the volume of the ROI box in cm3
category: measure
sources: 186, 376, 377
---
Use these two scripts as they are; change only the path, the names, the center, the size and the file path.

```python
# script 1: load the volume and create the ROI
vol = slicer.util.loadVolume(r'C:\data\ct.nrrd')
vol.SetName('MyVolume')
roi = slicer.mrmlScene.AddNewNodeByClass('vtkMRMLMarkupsROINode', 'MyROI')
roi.SetCenter([0.0, 0.0, 0.0])           # RAS center
roi.SetSize([20.0, 20.0, 10.0])          # full size in mm
print('LOADED', vol.GetName(), 'CREATED', roi.GetName())
```

```python
# script 2: send after the LOADED line
import vtk, numpy as np
vol = slicer.util.getNode('MyVolume')
roi = slicer.util.getNode('MyROI')
arr = slicer.util.arrayFromVolume(vol)
m = vtk.vtkMatrix4x4()
vol.GetIJKToRASMatrix(m)
k, j, i = np.indices(arr.shape)
ras = np.stack([i, j, k, np.ones_like(i)], -1) @ slicer.util.arrayFromVTKMatrix(m).T     # RAS position of every voxel center
d = np.abs(ras[..., :3] - np.array(roi.GetCenter()))
half = np.array(roi.GetSize()) / 2.0
inside = (d[..., 0] <= half[0]) & (d[..., 1] <= half[1]) & (d[..., 2] <= half[2])
values = arr[inside]
size = roi.GetSize()
results = {'mean': float(values.mean()), 'min': float(values.min()), 'max': float(values.max()), 'std': float(values.std()),
           'voxels': int(inside.sum()), 'roi_volume_cm3': size[0] * size[1] * size[2] / 1000.0}
wanted = ['mean']                # the measures the user asked for, in the order asked, e.g. ['max', 'std']
with open(r'C:\data\out\result.txt', 'w') as f:
    f.write(' '.join(str(results[w]) for w in wanted))
print('DONE', roi.GetName(), int(inside.sum()), 'voxels inside, written', [(w, results[w]) for w in wanted])
```

When `DONE` is printed the file is written: reply with the number and do not run either script again.

Only the volume of the ROI box, without an image: script 1 only creates the ROI, and script 2 is

```python
roi = slicer.util.getNode('MyROI')
size = roi.GetSize()
volume_cm3 = size[0] * size[1] * size[2] / 1000.0          # mm3 / 1000 = cm3
with open(r'C:\data\out\result.txt', 'w') as f:
    f.write(str(volume_cm3))
print('DONE', roi.GetName(), 'volume cm3', volume_cm3)
```

These do NOT exist: `roi.GetVoxels`, `vol.GetMeanInROI`, `roi.SetRadius`, `slicer.util.arrayFromROI`, `vtkMRMLAnnotationROINode` (old).
