---
description: Use when the user wants transforms nested: one transform put under another transform (parent, child, chain, kinematic chain, hierarchy), a node put under the inner transform, the world (RAS) position of a point under nested transforms written to a file, a transform chain flattened into one transform with the complete matrix to world coordinates, or only the inner transform hardened so that the node ends up directly under the outer transform
category: transform
sources: 271, 272, 273
---
Load files in a first script of its own. Then send ONE script: the two functions, a `make` line for every transform the user names (with `parent=` for a transform that is under another one), and only the block that was asked for.

```python
import vtk, numpy as np

def motion(translate=(0.0, 0.0, 0.0), rotate_deg=0.0, axis=(0, 0, 1)):     # axis: S (0, 0, 1), A (0, 1, 0), R (1, 0, 0)
    v = vtk.vtkTransform()
    v.Translate(translate[0], translate[1], translate[2])
    v.RotateWXYZ(rotate_deg, axis[0], axis[1], axis[2])
    return v.GetMatrix()

def make(name, matrix, parent=None):               # new linear transform; parent = the transform it is under
    t = slicer.mrmlScene.AddNewNodeByClass('vtkMRMLLinearTransformNode', name)
    t.SetMatrixTransformToParent(matrix)
    if parent:
        t.SetAndObserveTransformNodeID(parent.GetID())
    return t

outer = make('MyOuter', motion(translate=(10.0, 0.0, 0.0)))                      # translates 10 mm along R, under nothing
inner = make('MyInner', motion(rotate_deg=90.0, axis=(0, 0, 1)), parent=outer)   # rotates 90 degrees about S; MyInner is under MyOuter

# block A: a new point list under the inner transform and its world position in a file
points = slicer.mrmlScene.AddNewNodeByClass('vtkMRMLMarkupsFiducialNode', 'MyPoints')
points.AddControlPoint(5.0, 0.0, 0.0)
points.SetAndObserveTransformNodeID(inner.GetID())
w = points.GetNthControlPointPositionWorld(0)           # position after all transforms above it; nothing is hardened
with open(r'C:\data\out\world.txt', 'w') as f:
    f.write(str(w[0]) + ' ' + str(w[1]) + ' ' + str(w[2]))
print('DONE world position R A S', w[0], w[1], w[2])

# block B: one new transform holding the complete matrix from the innermost transform to world
m = vtk.vtkMatrix4x4()
inner.GetMatrixTransformToWorld(m)                      # inner and every transform above it combined
flat = make('MyInnerToWorld', m)                        # not under any transform
print('DONE', flat.GetName(), slicer.util.arrayFromTransformMatrix(flat).round(3).tolist())

# block C: a loaded node under the inner transform, then harden only the inner step
node = slicer.util.getNode('MyModel')
node.SetAndObserveTransformNodeID(inner.GetID())
m = vtk.vtkMatrix4x4()
inner.GetMatrixTransformToParent(m)                     # only the inner step
node.ApplyTransformMatrix(m)                            # moves the node's own points by the inner step
node.SetAndObserveTransformNodeID(outer.GetID())        # now directly under the outer transform, which stays un-hardened
print('DONE', node.GetName(), 'under', node.GetParentTransformNode().GetName())
```

A chain of three (`Tool` under `Arm`, `Arm` under `Table`) is three `make` lines: `table = make('Table', ...)`, `arm = make('Arm', ..., parent=table)`, `tool = make('Tool', ..., parent=arm)`; block B then uses `tool`. A transform that both rotates and translates: `motion(translate=(1.0, 2.0, 3.0), rotate_deg=30.0)`.

When `DONE` is printed the task is finished: reply; create each transform only once. Do not call `node.HardenTransform()` under nested transforms: it hardens the whole chain, not one step.

These do NOT exist: `t.SetParentTransformNode`, `t.SetAndObserveParentTransformNodeID`, `points.GetWorldPosition`, `t.SetMatrix`, `t.GetMatrixTransformToWorld()` without a matrix argument, `vtkTransform().RotateS`.
