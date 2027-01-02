---
description: Use when the user wants the landmark errors after a rigid landmark registration of a landmark list to another: the residual that remains at the registered landmarks in a table (Label and Error), the misplaced landmark (outlier) that sticks out with the largest remaining error, a rigid registration that leaves the misplaced landmark out, or the target registration error (TRE) of held-out landmarks that were not used for the registration
category: transform
sources: 248, 249, 250, 251
---
Both lists hold the same landmarks in the same order. Load both lists in a first script of its own (`slicer.util.loadMarkups(path)`, `SetName`, print `LOADED`). Then send this script once; change only the names and the six settings at the top.

```python
# script 2: send after the LOADED line
import vtk, numpy as np
fixed = slicer.util.getNode('MyFixedPoints')
moving = slicer.util.getNode('MyMovingPoints')     # the list that is registered to the fixed one
transform_name = 'MyLandmarkTransform'
fit_with = None             # None = use all landmarks; [0, 1, 2, 3] = compute the registration from L1 to L4 only (index = number - 1)
leave_out_worst = False     # True = leave the misplaced landmark (largest error) out and compute the registration again from the others
table_name = None           # 'MyErrors' = create a table node: Label and Error per landmark
worst_label_path = None     # r'C:\data\out\outlier.txt' = write the label of the landmark with the largest error to this file
errors_path = None          # r'C:\data\out\tre.txt' = write the errors of the landmarks in errors_of to this file
errors_of = [4, 5]          # L5 and L6: the landmarks whose errors go to errors_path, in this order

n = moving.GetNumberOfControlPoints()
labels = [moving.GetNthControlPointLabel(i) for i in range(n)]
P = np.array([moving.GetNthControlPointPosition(i) for i in range(n)])
F = np.array([fixed.GetNthControlPointPosition(i) for i in range(n)])

def fit(use):               # rigid registration from the landmarks in use; returns the matrix and all errors
    src = vtk.vtkPoints()
    dst = vtk.vtkPoints()
    for i in use:
        src.InsertNextPoint(P[i])
        dst.InsertNextPoint(F[i])
    lt = vtk.vtkLandmarkTransform()
    lt.SetSourceLandmarks(src)
    lt.SetTargetLandmarks(dst)
    lt.SetModeToRigidBody()
    lt.Update()
    M = slicer.util.arrayFromVTKMatrix(lt.GetMatrix())
    return M, np.linalg.norm(P @ M[:3, :3].T + M[:3, 3] - F, axis=1)

use = list(range(n)) if fit_with is None else list(fit_with)
M, errors = fit(use)
worst = int(errors.argmax())
if leave_out_worst:
    use = [i for i in use if i != worst]
    M, errors = fit(use)
t = slicer.mrmlScene.AddNewNodeByClass('vtkMRMLLinearTransformNode', transform_name)
slicer.util.updateTransformMatrixFromArray(t, M)
moving.SetAndObserveTransformNodeID(t.GetID())
if table_name:
    table = slicer.mrmlScene.AddNewNodeByClass('vtkMRMLTableNode', table_name)
    label_array = vtk.vtkStringArray()
    label_array.SetName('Label')
    error_array = vtk.vtkDoubleArray()
    error_array.SetName('Error')
    for i in range(n):
        label_array.InsertNextValue(labels[i])
        error_array.InsertNextValue(float(errors[i]))
    table.AddColumn(label_array)
    table.AddColumn(error_array)
if worst_label_path:
    with open(worst_label_path, 'w') as f:
        f.write(labels[worst])
if errors_path:
    with open(errors_path, 'w') as f:
        for i in errors_of:
            f.write(labels[i] + ': ' + str(round(float(errors[i]), 4)) + '\n')
print('DONE', t.GetName(), 'used', [labels[i] for i in use], 'largest error', labels[worst])
print('errors mm', [(labels[i], round(float(errors[i]), 3)) for i in range(n)])
```

When `DONE` is printed the task is finished (transform, table and files are made): reply with the printed errors; never run the script twice. An error is how far a registered landmark stays from its fixed landmark.
