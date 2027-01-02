---
description: Use when the user wants a volume shown with volume rendering in the 3D view, a volume rendering preset applied (CT-Bone, MR-Default, ...), or the volume rendering cropped with an ROI
category: view
sources: 33, 97, 116, 121
---
Use `slicer.modules.volumerendering.logic()` as is; script 2 needs no import line at its top. `CreateDefaultVolumeRenderingNodes(volumeNode)` returns one display node, not a list, so don't index it. Make it visible with `SetVisibility(True)`. Reset the camera on `lm.threeDWidget(0).threeDView()`, since the widget itself has no `resetCamera`.

These do NOT exist: `volumeNode.EnableVolumeRendering()`, `slicer.util.enableVolumeRendering`, `vrLogic.EnableVolumeRendering`, `vrLogic.SetVolumeToRender`, `vrLogic.ApplyPreset`, `dn.SetPreset`, `slicer.util.saveScreenshot`, `vtk.vtkScreenshot`, `dn.Copy(preset)`, `vrLogic.GetPresetNames()`, `dn.SetROINode`, `slicer.util.getNode('CT-Bone')`, `view.GetVolumes()`, `view.GetRenderers()`, `view.fit()`, `lm.threeDView(0)`, `lm.threeDWidgets()`, `slicer.vtk`. The 3D view has no slice logic and no composite node.

Load in a first script, then do the rendering in a second one:

```python
# script 1: only put the nodes in the scene
vol = slicer.util.loadVolume(r'C:\data\file.nrrd')
vol.SetName('MyVolume')
print('LOADED', vol.GetName(), vol.GetID())
```

```python
# script 2: send after the LOADED line; after an error fix and resend only this script
vol = slicer.util.getNode('MyVolume')
vrLogic = slicer.modules.volumerendering.logic()
dn = vrLogic.CreateDefaultVolumeRenderingNodes(vol)
dn.SetVisibility(True)
preset = None                  # only a preset name the user wrote, such as 'CT-Bone'; None when the user names no preset
if preset and vrLogic.GetPresetByName(preset):      # a name that does not exist gives None, and copying None crashes Slicer
    dn.GetVolumePropertyNode().Copy(vrLogic.GetPresetByName(preset))
crop_roi = None                # a name such as 'MyCropROI' only if the user asks for cropping with an ROI, otherwise None
crop_center = None             # center of the crop box in RAS such as (0.0, 0.0, 0.0) if the user gives one, otherwise None
crop_size = None               # size of the crop box in mm such as (30.0, 30.0, 20.0) if the user gives one, otherwise None
if crop_roi:
    roi = vrLogic.CreateROINode(dn)
    roi.SetName(crop_roi)
    if crop_center:
        roi.SetCenter(crop_center[0], crop_center[1], crop_center[2])
    if crop_size:
        roi.SetSize(crop_size[0], crop_size[1], crop_size[2])
    dn.SetCroppingEnabled(True)
v = slicer.app.layoutManager().threeDWidget(0).threeDView()
v.resetFocalPoint()
v.resetCamera()
black_no_box = False            # True for a black background without the bounding box
if black_no_box:
    v.mrmlViewNode().SetBackgroundColor(0, 0, 0)
    v.mrmlViewNode().SetBackgroundColor2(0, 0, 0)
    v.mrmlViewNode().SetBoxVisible(False)
picture = None                  # file path such as r'C:\data\out\view.png' if a picture of the 3D view is asked for
if picture:
    import ScreenCapture
    slicer.app.processEvents()
    v.forceRender()
    ScreenCapture.ScreenCaptureLogic().captureImageFromView(v, picture)
print(vol.GetName(), dn.GetClassName(), dn.GetVisibility(),
      [n.GetName() for n in slicer.util.getNodesByClass('vtkMRMLScalarVolumeNode')])
```

Uncomment only the lines that were asked for. For a black background, a hidden box or a picture of the view, send one more script afterwards (recipes `view3d_background_box_slices`, `capture_view_screenshot`). Before replying, check the printout: the display node class name contains `VolumeRendering`, its visibility is 1, and the volume appears only once. You cannot see the rendered image, so don't describe what it looks like.
