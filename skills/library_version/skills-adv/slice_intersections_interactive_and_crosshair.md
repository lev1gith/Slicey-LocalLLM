---
description: Use when the user wants the slice intersections shown: in each slice view the lines where the other slices intersect it (slice intersection lines), also made interactive (handles on the lines to drag, translate and rotate the slice planes), or the crosshair shown with a mode (basic, full intersection lines, ShowIntersection, hashmarks), a thickness (fine, medium, thick), placed at a RAS position, and the slice views moved to that position
category: view
sources: 204, 237
---
Slice intersections are switched on for all slice views at once through the application logic; the crosshair is the node named `'Crosshair'`. Load the volume in a first script of its own, then send this complete script with the switches set:

```python
# script 2: send after the LOADED line
appLogic = slicer.app.applicationLogic()
A = slicer.vtkMRMLApplicationLogic
show_intersections = False          # True shows the slice intersection lines in the slice views
interactive_intersections = False   # True adds the handles to drag and rotate the slice planes
if show_intersections or interactive_intersections:
    appLogic.SetIntersectingSlicesEnabled(A.IntersectingSlicesVisibility, True)
    appLogic.SetIntersectingSlicesEnabled(A.IntersectingSlicesInteractive, interactive_intersections)
    appLogic.SetIntersectingSlicesEnabled(A.IntersectingSlicesTranslation, interactive_intersections)
    appLogic.SetIntersectingSlicesEnabled(A.IntersectingSlicesRotation, interactive_intersections)
crosshair_mode = None               # 'ShowBasic', 'ShowIntersection', 'ShowSmallBasic', 'ShowHashmarks' ...; None leaves the crosshair as it is
crosshair_thickness = 'Fine'        # 'Fine', 'Medium' or 'Thick'
crosshair_position = None           # RAS such as (10.0, 20.0, 30.0), None to leave it where it is
jump_slices = False                 # True moves the Red, Yellow and Green slice views to crosshair_position
ch = slicer.util.getNode('Crosshair')
if crosshair_mode:
    ch.SetCrosshairMode(getattr(slicer.vtkMRMLCrosshairNode, crosshair_mode))
    ch.SetCrosshairThickness(getattr(slicer.vtkMRMLCrosshairNode, crosshair_thickness))
if crosshair_position:
    p = crosshair_position
    ch.SetCrosshairRAS(p[0], p[1], p[2])
    if jump_slices:
        slicer.modules.markups.logic().JumpSlicesToLocation(p[0], p[1], p[2], False)
print('DONE intersections visible', appLogic.GetIntersectingSlicesEnabled(A.IntersectingSlicesVisibility),
      'interactive', appLogic.GetIntersectingSlicesEnabled(A.IntersectingSlicesInteractive),
      'crosshair mode', ch.GetCrosshairMode(), 'thickness', ch.GetCrosshairThickness(), 'at', ch.GetCrosshairRAS())
```

When `DONE` shows the wanted values the task is finished: reply.

These do NOT exist: `sliceNode.SetIntersectingSlicesVisibility`, `sliceNode.SetSliceIntersectionVisibility`, `lm.setSliceIntersectionVisible`, `sliceWidget.setIntersectionInteractive`, `slicer.util.setSliceIntersection`, `ch.SetCrosshairToMedium`, `ch.SetThickness`, `slicer.util.setCrosshair`.
