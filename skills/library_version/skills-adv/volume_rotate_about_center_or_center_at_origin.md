---
description: Use when the user wants a volume (image) rotated about its own center with a transform so that the center of the volume stays in place, or wants a volume centered: moved so that its center is at the origin of the scene
category: transform
sources: 142, 143
---
Load the volume in a first script of its own and wait for its result:

```python
# script 1: only load
vol = slicer.util.loadVolume(r'C:\data\ct.nrrd')
vol.SetName('MyVolume')
print('LOADED', vol.GetName())
```

**Rotate about the center of the volume** (script 2, as it is; change names, angle and axis):

```python
import vtk
vol = slicer.util.getNode('MyVolume')
b = [0.0] * 6
vol.GetRASBounds(b)
c = [(b[0] + b[1]) / 2, (b[2] + b[3]) / 2, (b[4] + b[5]) / 2]      # center of the volume
v = vtk.vtkTransform()
v.Translate(c[0], c[1], c[2])
v.RotateZ(30.0)                    # degrees; S axis = RotateZ, A axis = RotateY, R axis = RotateX
v.Translate(-c[0], -c[1], -c[2])
t = slicer.mrmlScene.AddNewNodeByClass('vtkMRMLLinearTransformNode', 'MyRotation')
t.SetMatrixTransformToParent(v.GetMatrix())       # this line puts the rotation into the node
vol.SetAndObserveTransformNodeID(t.GetID())
print('DONE', t.GetName(), 'center', c, slicer.util.arrayFromTransformMatrix(t).round(3).tolist())
```

**Center the volume at the origin** (script 2, as it is):

```python
vol = slicer.util.getNode('MyVolume')
slicer.modules.volumes.logic().CenterVolume(vol)      # moves the image itself; no transform node is needed
b = [0.0] * 6
vol.GetRASBounds(b)
print('DONE center now', [(b[0] + b[1]) / 2, (b[2] + b[3]) / 2, (b[4] + b[5]) / 2])
```

When `DONE` is printed the task is finished: reply and do not run the script again. These do NOT exist: `vtkTransform().RotateS`, `vol.Center()`, `slicer.util.centerVolume`, `t.SetMatrix`, `vol.SetOrigin` as a way to rotate.
