---
description: Use when the user wants the gray scale of a volume set: a display range (the intensity shown black and the intensity shown white), a fixed window and level instead of the automatic window/level, or a window/level preset of the Volumes module applied in the slice views (CT lung, CT brain, CT abdomen, CT air, PET, DTI); not for volume rendering
category: view
sources: 206, 207
---
Window/level is on the volume's display node. Load the volume in a first script of its own, then send this complete script with ONE of the three switches set:

```python
# script 2: send after the LOADED line
vol = slicer.util.getNode('MyVolume')
d = vol.GetDisplayNode()
black_white_range = None     # such as (-200.0, 400.0): intensity shown black and intensity shown white; None if not asked
window_level = None          # such as (350.0, 40.0): window width and level; None if not asked
preset = None                # window/level preset: 'CT_LUNG', 'CT_BONE', 'CT_BRAIN', 'CT_ABDOMEN', 'CT_AIR', 'PET' or 'DTI'; None if not asked. (A volume rendering preset such as CT-Bone is something else: keep its name as the user wrote it.)
if black_white_range:
    d.SetAutoWindowLevel(False)                         # fixed setting, not automatic
    d.SetWindowLevelMinMax(black_white_range[0], black_white_range[1])
if window_level:
    d.SetAutoWindowLevel(False)
    d.SetWindowLevel(window_level[0], window_level[1])
if preset:
    slicer.modules.volumes.logic().ApplyVolumeDisplayPreset(d, preset)    # the preset names are exactly the seven above
print('DONE', vol.GetName(), 'auto', d.GetAutoWindowLevel(), 'window', d.GetWindow(), 'level', d.GetLevel(),
      'black at', d.GetWindowLevelMin(), 'white at', d.GetWindowLevelMax())
```

When `DONE` shows the wanted range or window and level the task is finished: reply. The CT lung preset gives window 1400 and level -500.

These do NOT exist: `vol.SetWindowLevel`, `d.SetWindowLevelPreset`, `d.SetPreset`, `d.ApplyPreset`, `slicer.util.setWindowLevel`, `d.SetDisplayRange`, `d.SetRange`, `d.SetMinMax`, a preset named `'CT-Lung'` or `'Lung'` (write `'CT_LUNG'`).
