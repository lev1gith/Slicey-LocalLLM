---
description: Use when the user wants the whole Slicer scene saved as a scene bundle (.mrb) or an .mrml scene file together with its data files
category: export
sources: 34
---
Save the whole scene with `slicer.util.saveScene(path)`. It returns `True` on success. Use a `.mrb` path for a single zip bundle, or `.mrml` for a scene file.

The bundle stores every node with its current name, so prepare the scene first:
1. In a first script, load each file and give it the requested name with `SetName`.
2. Wait for its `LOADED` line.
3. In a second script, call `saveScene` once, with the output path exactly as the user gave it. You don't need `saveNode` for each node.

A `.mrb` bundle contains the data. A `.mrml` scene file only refers to data files, so when the user wants the data saved with it, first save every data node into the scene file's folder and then save the scene:

```python
import os
folder = os.path.dirname(outPath)   # outPath ends with .mrml
os.makedirs(folder, exist_ok=True)
print(slicer.util.saveNode(v, os.path.join(folder, v.GetName() + ".nrrd")), slicer.util.saveNode(seg, os.path.join(folder, seg.GetName() + ".seg.nrrd")))
print(slicer.util.saveScene(outPath), os.listdir(folder))
```

These do NOT exist: `slicer.util.SaveScene`, `slicer.util.saveSceneAs`, `slicer.util.writeSceneToMrbFile`, `ExportSceneAsMrb`, `slicer.mrmlScene.GetActiveSegmentation`. Never create the `.mrb` with `write_text_file`. It must be a zip archive.

```python
# script 1: only put the nodes in the scene
v = slicer.util.loadVolume(r'C:\data\ct.nrrd')
v.SetName("MyVolume")
seg = slicer.util.loadSegmentation(r'C:\data\my.seg.nrrd')
seg.SetName("MySegmentation")
print('LOADED', v.GetName(), v.GetID(), seg.GetName(), seg.GetID())
```

```python
# script 2: send after the LOADED line; after an error fix and resend only this script
import os, zipfile
v = slicer.util.getNode("MyVolume")
seg = slicer.util.getNode("MySegmentation")
print([n.GetName() for n in slicer.util.getNodesByClass("vtkMRMLVolumeNode") + slicer.util.getNodesByClass("vtkMRMLSegmentationNode")])
ok = slicer.util.saveScene(outPath)   # outPath ends with .mrb
print(ok, os.path.exists(outPath), zipfile.ZipFile(outPath).namelist() if os.path.exists(outPath) else None)
```

Before replying, confirm that each requested name appears exactly once and that the archive contains a `.mrml` file plus one data file per node.
