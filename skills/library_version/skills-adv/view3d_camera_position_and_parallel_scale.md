---
description: Use when the user wants the camera of the 3D view set: camera position in RAS, focal point (the point it is looking at), view-up direction, the camera pointed straight at a model from above (from superior), from the front or from a side with the focal point at the center of the model, orthographic (parallel) projection with a parallel scale, or the cube, human or axes orientation marker shown in the 3D view in a size
category: view
sources: 232, 233, 234, 235
---
The camera of a 3D view is a camera node: `slicer.modules.cameras.logic().GetViewActiveCameraNode(viewNode)`. If a file must be loaded, load it in a first script of its own.

**Camera pointed at a model from a side** (from above, from the front, ...): send this short script as it is, with the name, `side` and `up` set from the comments. Do not work out positions or view-up yourself.

```python
view = slicer.app.layoutManager().threeDWidget('View1').mrmlViewNode()
camera = slicer.modules.cameras.logic().GetViewActiveCameraNode(view)
b = [0.0] * 6
slicer.util.getNode('MyModel').GetRASBounds(b)
center = [(b[0] + b[1]) / 2, (b[2] + b[3]) / 2, (b[4] + b[5]) / 2]
side = (-1, 0, 0)            # where the camera is, seen from the model: above/superior (0, 0, 1), below/inferior (0, 0, -1), front/anterior (0, 1, 0), back/posterior (0, -1, 0), left (-1, 0, 0), right (1, 0, 0)
up = (0, 0, 1)               # (0, 0, 1); but (0, 1, 0) when the camera is above or below (anterior is then at the top of the picture)
camera.SetFocalPoint(center)
camera.SetPosition([center[i] + 400.0 * side[i] for i in range(3)])
camera.SetViewUp(up)
camera.ResetClippingRange()
print('DONE camera at', camera.GetPosition(), 'looks at', camera.GetFocalPoint(), 'view-up', camera.GetViewUp())
```

**Any other camera setting**: send this complete script with the switches set:

```python
# script 2: send after the LOADED line (or as the only script when nothing is loaded)
view = slicer.app.layoutManager().threeDWidget('View1').mrmlViewNode()
camera = slicer.modules.cameras.logic().GetViewActiveCameraNode(view)
position = None              # camera position in RAS such as (0.0, -400.0, 100.0); None if not asked
focal_point = None           # the point the camera looks at, such as (0.0, 0.0, 0.0); None if not asked
view_up = None               # the direction that is up in the picture, such as (0.0, 0.0, 1.0) for superior; None if not asked
look_at_node = None          # name of a model to look at: the focal point becomes its center; None if not asked
look_from = 'Superior'       # where the camera is, with look_at_node: 'Superior' (above, looking straight down; anterior is then at the top of the picture), 'Inferior', 'Anterior' (in front), 'Posterior', 'Left' or 'Right'
orthographic = None          # True for orthographic (parallel) projection, False for perspective; None leaves it
parallel_scale = None        # parallel scale of the camera such as 60.0 (orthographic only); None leaves it
orientation_marker = None    # 'Cube', 'Human' or 'Axes' to show that orientation marker in the 3D view; None leaves it
marker_size = 'Medium'       # 'Small', 'Medium' or 'Large'
if look_at_node:
    b = [0.0] * 6
    slicer.util.getNode(look_at_node).GetRASBounds(b)
    focal_point = ((b[0] + b[1]) / 2, (b[2] + b[3]) / 2, (b[4] + b[5]) / 2)
    distance = 3.0 * max(b[1] - b[0], b[3] - b[2], b[5] - b[4]) + 100.0
    directions = {'Superior': ((0, 0, 1), (0, 1, 0)), 'Inferior': ((0, 0, -1), (0, 1, 0)), 'Anterior': ((0, 1, 0), (0, 0, 1)),
                  'Posterior': ((0, -1, 0), (0, 0, 1)), 'Left': ((-1, 0, 0), (0, 0, 1)), 'Right': ((1, 0, 0), (0, 0, 1))}
    direction, view_up = directions[look_from]      # keep this line as it is: set look_from above
    position = [focal_point[i] + distance * direction[i] for i in range(3)]
if focal_point:
    camera.SetFocalPoint(focal_point[0], focal_point[1], focal_point[2])
if position:
    camera.SetPosition(position[0], position[1], position[2])
if view_up:
    camera.SetViewUp(view_up[0], view_up[1], view_up[2])
if orthographic is not None:
    view.SetRenderMode(slicer.vtkMRMLViewNode.Orthographic if orthographic else slicer.vtkMRMLViewNode.Perspective)
    slicer.app.processEvents()
if parallel_scale is not None:
    camera.SetParallelScale(parallel_scale)
if orientation_marker:
    view.SetOrientationMarkerType(getattr(view, 'OrientationMarkerType' + orientation_marker))
    view.SetOrientationMarkerSize(getattr(view, 'OrientationMarkerSize' + marker_size))
camera.ResetClippingRange()
print('DONE camera at', camera.GetPosition(), 'looks at', camera.GetFocalPoint(), 'view-up', camera.GetViewUp(),
      'orthographic', view.GetRenderMode() == slicer.vtkMRMLViewNode.Orthographic, 'parallel scale', camera.GetParallelScale(),
      'marker', view.GetOrientationMarkerTypeAsString(view.GetOrientationMarkerType()), view.GetOrientationMarkerSizeAsString(view.GetOrientationMarkerSize()))
```

When `DONE` shows the wanted values the task is finished: reply.

These do NOT exist: `view.SetCameraPosition`, `view.GetCamera()`, `view.GetCameraNode()`, `threeDView().camera()`, `threeDView().setCameraPosition`, `view.SetParallelScale`, `camera.LookAt`, `camera.SetViewDirection`.
