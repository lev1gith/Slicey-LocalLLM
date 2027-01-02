---
description: Use when the user wants the display of a volume in the slice views changed: interpolation turned off (sharp voxel blocks, pixelated), a display threshold so that only an intensity range is shown, or a color legend (color bar, scalar bar) shown for the volume
category: view
sources: 105, 111, 114
---
These settings are on the volume's display node. Load the volume in a first script of its own, then send one script with only the lines that were asked for:

```python
# script 2: send after the LOADED line
vol = slicer.util.getNode('MyVolume')
d = vol.GetDisplayNode()
d.SetInterpolate(0)                    # no interpolation: sharp voxel blocks (1 turns it back on)
d.SetApplyThreshold(1)                 # display threshold on ...
d.SetThreshold(100, 1300)              # ... show only intensities from 100 to 1300
print('DONE', vol.GetName(), 'interpolate', d.GetInterpolate(), 'threshold on', d.GetApplyThreshold(), d.GetLowerThreshold(), d.GetUpperThreshold())
```

For a color legend (color bar) script 2 is instead exactly this:

```python
vol = slicer.util.getNode('MyVolume')
legend = slicer.modules.colors.logic().AddDefaultColorLegendDisplayNode(vol)
legend.SetVisibility(True)
print('DONE legend of', vol.GetName(), 'visible', legend.GetVisibility())
```

When `DONE` shows the wanted values the task is finished: reply.

These do NOT exist: `vol.SetInterpolate`, `d.SetInterpolation`, `d.SetLowerThreshold`, `d.SetDisplayThreshold`, `slicer.util.showColorLegend`, `vol.CreateColorLegend`, `d.SetScalarBarVisibility`.
