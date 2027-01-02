---
description: Use when the user wants a linear transform made from a given 4x4 matrix, from a translation or a rotation, the inverse of a transform as a second transform, two transforms combined (concatenated, composed) into one, the pose of one transform relative to another (in the coordinate system of the other), a transform saved to a file (.h5, .tfm), a transform loaded from a file and applied to a node, or the translation of a transform read out
category: transform
sources: 134, 135, 136, 137, 144, 145, 275, 288, 296
---
The matrix of a linear transform is a 4x4 numpy array; the last column is the translation (R, A, S). Copy the two functions, then keep only the lines of the transforms that were asked for, with the user's names and numbers. `motion(...)` and `np.linalg.inv(...)` do all the math: do not write matrices by hand or negate numbers for an inverse. Everything goes in one script (load files in a script before it).

```python
import vtk, numpy as np

def make(name, M):                                   # new linear transform node with matrix M
    t = slicer.mrmlScene.AddNewNodeByClass('vtkMRMLLinearTransformNode', name)
    slicer.util.updateTransformMatrixFromArray(t, np.array(M, dtype=float))
    return t

def motion(rotate_s_deg=0.0, translate=(0.0, 0.0, 0.0)):      # numpy matrix: rotation about the S axis, then the translation
    v = vtk.vtkTransform()
    v.Translate(translate[0], translate[1], translate[2])
    v.RotateZ(rotate_s_deg)                          # S axis = RotateZ, A axis = RotateY, R axis = RotateX
    return slicer.util.arrayFromVTKMatrix(v.GetMatrix())

turn = motion(rotate_s_deg=90.0)                             # a rotation by 90 degrees about the S axis
shift = motion(translate=(10.0, 0.0, 0.0))                   # a translation by 10 mm along R
forward = motion(rotate_s_deg=30.0, translate=(10.0, 20.0, 30.0))    # ONE transform that rotates and then translates
t1, t2 = make('MyTurn', turn), make('MyShift', shift)        # one make(...) for EVERY transform the user names, also the two that get combined
t3 = make('MyCombined', slicer.util.arrayFromTransformMatrix(t2) @ slicer.util.arrayFromTransformMatrix(t1))   # combined from the nodes t1 and t2: t1 (turn) applied first, t2 (shift) after it; the later one stands on the left of @
t4 = make('MyForward', forward)
t5 = make('MyBackward', np.linalg.inv(forward))              # the inverse of MyForward: np.linalg.inv of its matrix
tm = make('MyMatrix', np.array([[1, 0, 0, 5], [0, 1, 0, -8], [0, 0, 1, 12], [0, 0, 0, 1]]))   # matrix given as rows
tr = make('MyShiftInTurn', np.linalg.inv(turn) @ shift)      # pose of MyShift relative to MyTurn: the matrix M for which turn @ M equals shift
print('DONE', [(t.GetName(), slicer.util.arrayFromTransformMatrix(t).round(3).tolist()) for t in slicer.util.getNodesByClass('vtkMRMLLinearTransformNode')])
```

The matrices are numpy arrays; `@` does not work on Python lists. Create each transform only once.

**Files and translation** (own script):

```python
print('SAVED', slicer.util.saveNode(slicer.util.getNode('MyShift'), r'C:\data\out\my.h5'))    # save a transform
t = slicer.util.loadTransform(r'C:\data\my.h5')                                                # load a transform
M = slicer.util.arrayFromTransformMatrix(t)
print('translation R A S', M[0, 3], M[1, 3], M[2, 3])
with open(r'C:\data\out\translation.txt', 'w') as f:
    f.write(str(M[0, 3]) + ' ' + str(M[1, 3]) + ' ' + str(M[2, 3]))
node = slicer.util.getNode('MyModel')
node.SetAndObserveTransformNodeID(t.GetID())         # move a node with it
node.HardenTransform()                               # only if the move must be permanent (hardened)
```

When `DONE` or the asked values are printed, reply. These do NOT exist: `t.SetMatrix`, `t.GetTranslation()`, `t.SetTranslation`, `slicer.util.arrayFromTransform`, `slicer.util.saveTransform`, `t.Concatenate`, `vtkTransform().RotateS`.
