---
description: Use when the user wants volume rendering with an option changed: the ray casting technique of the 3D view set to maximum intensity projection (MIP) or minimum intensity projection, the CPU ray casting renderer (VTK CPU Ray Casting) instead of the GPU one, the volume rendering quality (Adaptive, Normal, Maximum), surface smoothing, or the transfer functions (scalar opacity and color) of a preset shifted towards higher or lower intensity values like the Shift slider
category: view
sources: 210, 213, 214, 215
---
Technique, quality and surface smoothing are settings of the 3D view node; the renderer (GPU or CPU) is the class of the volume rendering display node; the shift moves the points of the transfer functions. Load the volume in a first script of its own, then send this complete script with the switches set:

```python
# script 2: send after the LOADED line
vol = slicer.util.getNode('MyVolume')
use_cpu_ray_casting = False    # True for the 'VTK CPU Ray Casting' renderer; False for the default GPU renderer
preset = None                  # preset name the user wrote, such as 'CT-AAA' or 'CT-Bone'; None when no preset is named
shift = 0.0                    # intensity units to shift the transfer functions (150.0 towards higher values, -150.0 towards lower); 0.0 for no shift
technique = None               # 'MaximumIntensityProjection', 'MinimumIntensityProjection' or 'Composite'; None leaves it
quality = None                 # 'Adaptive', 'Normal' or 'Maximum'; None leaves it
surface_smoothing = None       # True or False; None leaves it
vrLogic = slicer.modules.volumerendering.logic()
if use_cpu_ray_casting:
    for i in range(vol.GetNumberOfDisplayNodes()):                  # hide a GPU rendering made earlier
        if vol.GetNthDisplayNode(i).IsA('vtkMRMLVolumeRenderingDisplayNode'):
            vol.GetNthDisplayNode(i).SetVisibility(False)
    dn = vrLogic.CreateVolumeRenderingDisplayNode('vtkMRMLCPURayCastVolumeRenderingDisplayNode')
    slicer.mrmlScene.AddNode(dn)
    vol.AddAndObserveDisplayNodeID(dn.GetID())
    vrLogic.UpdateDisplayNodeFromVolumeNode(dn, vol)
else:
    dn = vrLogic.CreateDefaultVolumeRenderingNodes(vol)
dn.SetVisibility(True)
prop = dn.GetVolumePropertyNode()
if preset and vrLogic.GetPresetByName(preset):
    prop.Copy(vrLogic.GetPresetByName(preset))
if shift:
    for f, size in [(prop.GetVolumeProperty().GetScalarOpacity(), 4), (prop.GetVolumeProperty().GetRGBTransferFunction(), 6)]:
        points = []
        for i in range(f.GetSize()):
            v = [0.0] * size
            f.GetNodeValue(i, v)
            points.append([v[0] + shift] + v[1:])        # move the point along the intensity axis, keep its values
        f.RemoveAllPoints()
        for v in points:
            f.AddPoint(*v) if size == 4 else f.AddRGBPoint(*v)
view = slicer.app.layoutManager().threeDWidget('View1').mrmlViewNode()
if technique:
    view.SetRaycastTechnique(getattr(slicer.vtkMRMLViewNode, technique))
if quality:
    view.SetVolumeRenderingQuality(getattr(slicer.vtkMRMLViewNode, quality))
if surface_smoothing is not None:
    view.SetVolumeRenderingSurfaceSmoothing(surface_smoothing)
r = prop.GetVolumeProperty().GetScalarOpacity().GetRange()
print('DONE', vol.GetName(), dn.GetClassName(), 'visible', dn.GetVisibility(), 'opacity function from', r, 'technique', view.GetRaycastTechnique(),
      'quality', view.GetVolumeRenderingQuality(), 'smoothing', view.GetVolumeRenderingSurfaceSmoothing())
```

When `DONE` is printed the task is finished: reply. Send the script only once: a second run would shift the functions again. Technique numbers: 0 composite, 2 maximum intensity projection, 3 minimum; quality: 0 adaptive, 1 normal, 2 maximum.

These do NOT exist: `dn.SetRaycastTechnique`, `dn.SetQuality`, `vrLogic.SetRenderer`, `vrLogic.ShiftTransferFunction`, `prop.Shift`, `dn.SetShift`, `view.SetMIP`, `slicer.vtkMRMLViewNode.MIP`, `vrLogic.CreateVolumeRenderingDisplayNode('VTK CPU Ray Casting')` (pass the class name).
