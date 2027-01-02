---
description: Use when the user wants image intensities sampled into a table node: the intensity of a volume at every landmark of a point list (columns Label and Intensity, one row per landmark), or the intensity profile along a line markup sampled at a number of evenly spaced points (columns Distance and Intensity)
category: measure
sources: 379, 380
---
Script 1 puts the nodes in the scene: the volume and either the loaded landmarks or the new line. Script 2 fills the table; change only the names, `samples_along_line` and `columns`.

```python
# script 1 for landmarks: only load
vol = slicer.util.loadVolume(r'C:\data\ct.nrrd')
vol.SetName('MyVolume')
markup = slicer.util.loadMarkups(r'C:\data\points.mrk.json')
markup.SetName('MyMarkup')
print('LOADED', vol.GetName(), markup.GetName(), markup.GetNumberOfControlPoints(), 'points')
```

```python
# script 1 for a profile: load the volume and create the line
vol = slicer.util.loadVolume(r'C:\data\ct.nrrd')
vol.SetName('MyVolume')
markup = slicer.mrmlScene.AddNewNodeByClass('vtkMRMLMarkupsLineNode', 'MyMarkup')
markup.AddControlPoint([-30.0, 6.0, 4.0])
markup.AddControlPoint([30.0, 6.0, 4.0])
print('LOADED', vol.GetName(), 'CREATED', markup.GetName(), markup.GetNumberOfControlPoints(), 'points')
```

```python
# script 2: send after the LOADED line
import vtk, numpy as np
vol = slicer.util.getNode('MyVolume')
markup = slicer.util.getNode('MyMarkup')
arr = slicer.util.arrayFromVolume(vol)            # indexed [k, j, i]
m = vtk.vtkMatrix4x4()
vol.GetRASToIJKMatrix(m)

def value_at(ras):                                 # intensity of the voxel at a RAS position
    i, j, k = [int(round(c)) for c in m.MultiplyPoint([ras[0], ras[1], ras[2], 1.0])[:3]]
    return float(arr[k, j, i])

P = [np.array(markup.GetNthControlPointPosition(i)) for i in range(markup.GetNumberOfControlPoints())]
samples_along_line = None        # None: one row per landmark; 61: the markup is a line, sample 61 evenly spaced points, both end points included
columns = ('Label', 'Intensity') # for a profile: ('Distance', 'Intensity')
if samples_along_line:
    steps = np.linspace(0.0, 1.0, samples_along_line)
    first = [float(np.linalg.norm(P[1] - P[0]) * t) for t in steps]          # distance in mm from the first point
    intensity = [value_at(P[0] + (P[1] - P[0]) * t) for t in steps]
else:
    first = [markup.GetNthControlPointLabel(i) for i in range(len(P))]
    intensity = [value_at(p) for p in P]

tbl = slicer.mrmlScene.GetFirstNodeByName('MyTable') or slicer.mrmlScene.AddNewNodeByClass('vtkMRMLTableNode', 'MyTable')
tbl.RemoveAllColumns()
first_col = vtk.vtkDoubleArray() if samples_along_line else vtk.vtkStringArray()
first_col.SetName(columns[0])
intensity_col = vtk.vtkDoubleArray()
intensity_col.SetName(columns[1])
for a, b in zip(first, intensity):
    first_col.InsertNextValue(a)
    intensity_col.InsertNextValue(b)
tbl.AddColumn(first_col)
tbl.AddColumn(intensity_col)
print('DONE table', tbl.GetName(), tbl.GetNumberOfRows(), 'rows', list(zip(first, intensity))[:8])
```

When `DONE` is printed the table is filled: reply and do not run it again. The table is a node in the scene, not a file.

These do NOT exist: `tbl.AddColumn(name)` with a text, `tbl.AddRow`, `tbl.SetCellText` before the columns exist, `vol.GetVoxelValue`, `line.GetIntensityProfile`, `slicer.util.getVoxelValue`, `vtkMRMLMarkupsRulerNode`. `pandas` is not installed.
