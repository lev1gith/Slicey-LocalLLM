---
description: Use when the user wants a number computed over all voxels of an image and written to a file: the mean intensity over all of its voxels or of only those voxels brighter than a threshold, a percentile of its voxel intensities (99th percentile), how many voxels have an intensity in a range (count) and their total volume in mL, where the brightest voxel is (its RAS position and intensity), the center of a bright region (the mean position of these voxels as R, A, S), or the mean intensity of every axial slice in a table node (columns Slice and Mean)
category: measure
sources: 45, 196, 382, 383, 384, 385, 386
---
Load the volume in a first script of its own (`vol = slicer.util.loadVolume(path)`, `vol.SetName('MyVolume')`, print `LOADED`). Then send this script once; change only the name, the numbers, `wanted`, `table_name` and the file path.

```python
# script 2: send after the LOADED line
import vtk, numpy as np
vol = slicer.util.getNode('MyVolume')
arr = slicer.util.arrayFromVolume(vol)                 # indexed [k, j, i]; k is the axial slice index
m = vtk.vtkMatrix4x4()
vol.GetIJKToRASMatrix(m)
M = slicer.util.arrayFromVTKMatrix(m)

def ras_of(kji):                                        # RAS position in mm of a voxel index given as (k, j, i)
    return (M @ [kji[2], kji[1], kji[0], 1.0])[:3].tolist()

selected = (arr >= 100) & (arr <= 150)                  # the voxels of interest: a range with both ends included; brighter than a threshold: arr > 1000
count = int(selected.sum())
volume_ml = count * float(np.prod(vol.GetSpacing())) / 1000.0
results = {'mean_all': [float(arr.mean())],                         # mean over all voxels
           'mean_of_selected': [float(arr[selected].mean())] if count else [],
           'percentile': [float(np.percentile(arr, 99))],           # 99 = the 99th percentile
           'count_and_volume_ml': [count, volume_ml],
           'center_of_selected': ras_of(np.argwhere(selected).mean(axis=0)) if count else [],      # mean position R, A, S
           'brightest_position_and_value': ras_of(np.unravel_index(arr.argmax(), arr.shape)) + [float(arr.max())],
           'darkest_position_and_value': ras_of(np.unravel_index(arr.argmin(), arr.shape)) + [float(arr.min())]}
wanted = 'percentile'            # one key of results; None when only the table is wanted
if wanted:
    with open(r'C:\data\out\result.txt', 'w') as f:
        f.write(' '.join(str(x) for x in results[wanted]))

table_name = None                # 'MyTable': table node with the mean intensity of every axial slice
columns = ('Slice', 'Mean')
if table_name:
    tbl = slicer.mrmlScene.GetFirstNodeByName(table_name) or slicer.mrmlScene.AddNewNodeByClass('vtkMRMLTableNode', table_name)
    tbl.RemoveAllColumns()
    slice_col = vtk.vtkDoubleArray()
    slice_col.SetName(columns[0])
    mean_col = vtk.vtkDoubleArray()
    mean_col.SetName(columns[1])
    for k in range(arr.shape[0]):
        slice_col.InsertNextValue(k)
        mean_col.InsertNextValue(float(arr[k].mean()))
    tbl.AddColumn(slice_col)
    tbl.AddColumn(mean_col)
    print('TABLE', tbl.GetName(), tbl.GetNumberOfRows(), 'rows')
print('DONE', wanted, results)
```

When `DONE` is printed the file is written (or the table is filled): reply with the printed values and do not run it again.

Notes: a voxel index is not a RAS position; always convert with `ras_of`. The table is made once by this script; do not create it in another script. These do NOT exist: `vol.GetVoxelValue`, `vol.GetMaxPosition`, `arr[ras]`, `vol.GetPercentile`, `tbl.AddColumn(name)` with a text, `tbl.AddRow`.
