---
description: Use when the user wants a line markup created between two positions on an image and the image intensity along that line measured: the highest (maximum), lowest or mean intensity along the line, or the intensity profile
category: measure
sources: 185
---
Use these two scripts as they are; change only the path, the names, the two end points and the file path.

```python
# script 1: load the volume and create the line
vol = slicer.util.loadVolume(r'C:\data\ct.nrrd')
vol.SetName('MyVolume')
line = slicer.mrmlScene.AddNewNodeByClass('vtkMRMLMarkupsLineNode', 'MyLine')
line.AddControlPoint([-25.0, 0.0, 0.0])
line.AddControlPoint([25.0, 0.0, 0.0])
print('LOADED', vol.GetName(), 'CREATED', line.GetName(), line.GetNumberOfControlPoints(), 'points')
```

```python
# script 2: send after the LOADED line
import vtk, numpy as np
vol = slicer.util.getNode('MyVolume')
line = slicer.util.getNode('MyLine')
arr = slicer.util.arrayFromVolume(vol)            # indexed [k, j, i]
m = vtk.vtkMatrix4x4()
vol.GetRASToIJKMatrix(m)
start = np.array(line.GetNthControlPointPosition(0))
end = np.array(line.GetNthControlPointPosition(1))
values = []
for t in np.linspace(0.0, 1.0, 200):
    p = start + (end - start) * t
    i, j, k = [int(round(c)) for c in m.MultiplyPoint([p[0], p[1], p[2], 1.0])[:3]]
    values.append(float(arr[k, j, i]))
highest = max(values)                              # min(values) for the lowest, sum(values) / len(values) for the mean
with open(r'C:\data\out\result.txt', 'w') as f:
    f.write(str(highest))
print('DONE highest intensity along', line.GetName(), highest)
```

When `DONE` is printed the file is written: reply with the number; do not run either script again.

These do NOT exist: `slicer.util.addLineMarkup`, `slicer.modules.markups.MarkupsFiducialNode`, `line.GetIntensityProfile`, `vol.GetVoxelValue`, `vtkMRMLLineMarkupNode`, `vtkMRMLMarkupsRulerNode`.
