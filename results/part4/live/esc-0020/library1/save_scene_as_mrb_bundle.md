---
description: Use when the user wants the whole Slicer scene saved to one file, either a .mrb bundle or a .mrml scene file, with or without the data files stored beside it
category: export
sources: 34, esc-0020
---
Save the whole scene with `slicer.util.saveScene(path)`. It returns `True` on success. The file extension decides what is written:

- **`.mrb`**: a single zip archive with the scene and a copy of all its data. `saveScene` is all you need.
- **`.mrml`**: only the scene description (XML), with links to the data files. The data is NOT copied. If the user wants the data stored beside the scene, first save each data node into that folder with `slicer.util.saveNode(node, filePath)`, which also makes the node point to the new file. Then call `slicer.mrmlScene.SetRootDirectory(folder)` and `saveScene`, so the links are relative.

Before saving:
1. Reuse data that is already loaded: get it with `slicer.util.getNode(name)`. Only load files that are not in the scene yet.
2. Give nodes the names the user asked for with `SetName`.
3. If your own earlier script loaded the same file twice, remove the extra copy with `slicer.mrmlScene.RemoveNode(node)`. Do not remove the user's other nodes.

Extensions for `saveNode`: volumes `.nrrd`, segmentations `.seg.nrrd`, models `.vtk` or `.stl`, markups `.mrk.json`.

These do NOT exist: `slicer.util.SaveScene`, `slicer.util.saveSceneAs`, `slicer.util.writeSceneToMrbFile`, `ExportSceneAsMrb`, `slicer.mrmlScene.GetActiveSegmentation`. Never create a `.mrb` or `.mrml` with `write_text_file`.

Example for a `.mrml` with its data files. Set `folder` to the user's output folder first:

```python
import os, re
os.makedirs(folder, exist_ok=True)
v = slicer.util.getNode('MyVolume')
mk = slicer.util.getNode('MyPoints')
# .mrml only: write the data files into the folder first
print(slicer.util.saveNode(v, folder + '/MyVolume.nrrd'))
print(slicer.util.saveNode(mk, folder + '/MyPoints.mrk.json'))
slicer.mrmlScene.SetRootDirectory(folder)
scenePath = folder + '/MyScene.mrml'
ok = slicer.util.saveScene(scenePath)
print(ok, sorted(os.listdir(folder)))
print(re.findall(r'fileName="([^"]*)"', open(scenePath).read()))
```

For a `.mrb`, skip the `saveNode` and `SetRootDirectory` lines and call `slicer.util.saveScene(folder + '/MyScene.mrb')`. Do not run the last `print` on it, because a `.mrb` is a zip file, not text.

Before replying, check that `ok` is `True` and each node the user named appears once. For a `.mrml` with data files, check that the folder holds the scene file and one data file per saved node, and that the printed links point to those files. For a `.mrb`, `zipfile.ZipFile(path).namelist()` should list a `.mrml` and the data files. Never tell the user that a `.mrml` contains the data itself.
