---
description: Use when the user wants the whole Slicer scene saved to one file, either a .mrb bundle or a .mrml scene file, with or without the data files stored beside it
category: export
sources: 34, esc-0020
---
Save the whole scene with `slicer.util.saveScene(scenePath)`. It returns `True` on success.

**Keep the user's file name.** Copy the full path they gave into `scenePath` without changing it. Add no suffix, and don't name the file after the folder. A scene file may share its base name with a data file, because the extensions differ.

The extension decides what is written:
- **`.mrb`**: one zip archive holding the scene and all its data. `saveScene` is enough.
- **`.mrml`**: only the scene description, with links to the data files. The data is NOT copied. If the user wants the data in the same folder, first call `slicer.util.saveNode(node, filePath)` for each data node, then `slicer.mrmlScene.SetRootDirectory(folder)`, then `saveScene`.

Data file extensions: volumes `.nrrd`, segmentations `.seg.nrrd`, models `.vtk`, markups `.mrk.json`.

If the data is already in the scene, get it with `slicer.util.getNode(name)`. Only load files that are not loaded yet, and load each one once.

These do NOT exist: `slicer.util.SaveScene`, `slicer.util.saveSceneAs`, `slicer.util.writeSceneToMrbFile`. Never create a scene file with `write_text_file`.

```python
import os
scenePath = '...'   # the full path exactly as the user wrote it
folder = os.path.dirname(scenePath)
os.makedirs(folder, exist_ok=True)
# load only what is not in the scene yet
vol = slicer.util.loadVolume(volPath)
vol.SetName('MyVolume')
mk = slicer.util.loadMarkups(markupsPath)
mk.SetName('MyPoints')
# only for .mrml with its data files; skip this block for .mrb
for node, ext in [(vol, '.nrrd'), (mk, '.mrk.json')]:
    print(slicer.util.saveNode(node, os.path.join(folder, node.GetName() + ext)))
slicer.mrmlScene.SetRootDirectory(folder)
# always
ok = slicer.util.saveScene(scenePath)
print(ok, os.path.basename(scenePath), sorted(os.listdir(folder)))
```

Before replying, make sure `saveScene` printed `True` and the printed file name matches the one the user asked for. If the name is wrong, save again with the correct path and delete only the wrongly named scene file you just made. For a `.mrml` saved with its data, the folder must also hold one data file per data node. Never tell the user that a `.mrml` contains the data itself.
