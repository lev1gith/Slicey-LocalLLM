---
description: Use when the user wants a linear transform created that scales a model (by 2 in every direction, or another factor), applied to the model and hardened, and then the volume (mm3) or surface area of the scaled model written to a file
category: measure
sources: 392
---
Use these two scripts as they are; change only the path, the names, the scale factors and the file path.

```python
# script 1: only load
model = slicer.util.loadModel(r'C:\data\model.stl')
model.SetName('MyModel')
print('LOADED', model.GetName(), model.GetPolyData().GetNumberOfPoints(), 'points')
```

```python
# script 2: send after the LOADED line; run it once only
import vtk
model = slicer.util.getNode('MyModel')
scale = [2.0, 2.0, 2.0]                   # factor along R, A, S
t = slicer.mrmlScene.GetFirstNodeByName('MyTransform') or slicer.mrmlScene.AddNewNodeByClass('vtkMRMLLinearTransformNode', 'MyTransform')
m = vtk.vtkMatrix4x4()
m.SetElement(0, 0, scale[0])
m.SetElement(1, 1, scale[1])
m.SetElement(2, 2, scale[2])
t.SetMatrixTransformToParent(m)
model.SetAndObserveTransformNodeID(t.GetID())
harden = True                             # False: leave the model under the transform
if harden:
    model.HardenTransform()               # the points of the mesh are now scaled; the transform node stays in the scene
mp = vtk.vtkMassProperties()
mp.SetInputData(model.GetPolyData())
mp.Update()
volume = mp.GetVolume()                   # mm3
area = mp.GetSurfaceArea()                # mm2
with open(r'C:\data\out\result.txt', 'w') as f:
    f.write(str(volume))
print('DONE', model.GetName(), 'hardened', model.GetParentTransformNode() is None, 'volume mm3', volume, 'surface area mm2', area)
```

When `DONE` is printed the file is written: reply with the volume. Do not run script 2 again: it would scale the model a second time.

These do NOT exist: `model.GetVolume()`, `t.SetScale`, `slicer.util.createTransform`, `model.ApplyTransform(t)` with a node, `model.SetAndObserveTransformNode`, `slicer.vtkMRMLTransformNode.Harden`.
