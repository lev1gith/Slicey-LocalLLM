---
description: Use when the user wants a slice view setting changed: orientation marker (human, cube, axes), ruler, slice intersection lines, linked control of the slice views, field of view (zoom), thick slab reconstruction (maximum intensity projection, MIP), the crosshair, or two volumes side by side in different slice views
category: view
sources: 100, 101, 102, 103, 104, 112, 113, 117
---
Slice view settings are on the slice node of each view (`Red`, `Yellow`, `Green`). If a file must be loaded, load it in a first script of its own. Then send one script with only the lines that were asked for:

```python
import vtk
lm = slicer.app.layoutManager()
A = slicer.vtkMRMLAbstractViewNode
for name in ['Red', 'Yellow', 'Green']:          # only the views that were asked for
    sn = lm.sliceWidget(name).mrmlSliceNode()
    sn.SetOrientationMarkerType(A.OrientationMarkerTypeHuman)    # also OrientationMarkerTypeCube, OrientationMarkerTypeAxes, OrientationMarkerTypeNone
    sn.SetRulerType(A.RulerTypeThin)                             # also RulerTypeThick, RulerTypeNone
    lm.sliceWidget(name).mrmlSliceCompositeNode().SetLinkedControl(True)    # link the slice views
    sn.SetSlabReconstructionEnabled(True)                        # thick slab ...
    sn.SetSlabReconstructionType(vtk.VTK_IMAGE_SLAB_MAX)         # ... maximum intensity; write the vtk name, not a number (also VTK_IMAGE_SLAB_MIN, VTK_IMAGE_SLAB_MEAN)
    sn.SetSlabReconstructionThickness(10.0)                      # ... thickness in mm
    fov = sn.GetFieldOfView()
    sn.SetFieldOfView(100.0, 100.0 * fov[1] / fov[0], fov[2])    # field of view 100 mm wide, same aspect ratio; no FitSliceToAll() after it
slicer.app.applicationLogic().SetIntersectingSlicesEnabled(slicer.vtkMRMLApplicationLogic.IntersectingSlicesVisibility, True)   # slice intersection lines
ch = slicer.util.getNode('Crosshair')
ch.SetCrosshairMode(slicer.vtkMRMLCrosshairNode.ShowBasic)       # show the crosshair
ch.SetCrosshairRAS(10.0, 20.0, 30.0)                             # and place it
red = lm.sliceWidget('Red').mrmlSliceNode()
print('DONE marker', red.GetOrientationMarkerType(), 'ruler', red.GetRulerType(), 'fov', red.GetFieldOfView(), 'slab', red.GetSlabReconstructionEnabled(), red.GetSlabReconstructionThickness(), 'crosshair', ch.GetCrosshairRAS())
```

**Field of view (zoom) of one view only**, complete script after the loading script:

```python
sn = slicer.app.layoutManager().sliceWidget('Red').mrmlSliceNode()
fov = sn.GetFieldOfView()
sn.SetFieldOfView(100.0, 100.0 * fov[1] / fov[0], fov[2])    # 100 mm wide, same aspect ratio
print('DONE fov', sn.GetFieldOfView())
```

**Two volumes side by side** (in a script after the loading script):

```python
lm = slicer.app.layoutManager()
lm.setLayout(slicer.vtkMRMLLayoutNode.SlicerLayoutSideBySideView)      # Red and Yellow next to each other
lm.sliceWidget('Red').mrmlSliceCompositeNode().SetBackgroundVolumeID(slicer.util.getNode('MyVolumeA').GetID())
lm.sliceWidget('Yellow').mrmlSliceCompositeNode().SetBackgroundVolumeID(slicer.util.getNode('MyVolumeB').GetID())
print('DONE layout', lm.layout)
```

Delete every line that was not asked for; a setting for one view only is written without the `for` loop, on `lm.sliceWidget('Red').mrmlSliceNode()`. When `DONE` shows the wanted values the task is finished: reply.

These do NOT exist: `sliceWidget.setOrientationMarker`, `sn.SetRuler`, `sn.SetZoom`, `sn.SetLinkedControl` (it is on the composite node), `lm.setSliceIntersectionVisible`, `slicer.util.setSliceViewerLayers(link=...)`, `sn.SetSlabMode`, `slicer.vtkMRMLSliceCompositeNode.SlabReconstruction...`, `slicer.vtkMRMLSliceNode.SlabReconstruction...` (the type is `vtk.VTK_IMAGE_SLAB_MAX`), `slicer.util.setCrosshair`.
