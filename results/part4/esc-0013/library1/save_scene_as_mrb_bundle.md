---
description: Use when the user wants the whole Slicer scene saved as a scene bundle (.mrb) or an .mrml scene file
category: export
sources: 34
---
Save the whole scene with `slicer.util.saveScene(path)`. It returns `True` on success. Use a `.mrb` path for a single zip bundle, or `.mrml` for a scene file.

The bundle stores every node with its current name, so prepare the scene first:
1. Load each file once and give it the requested name with `SetName`. If a failed script already loaded a file, get the node with `slicer.util.getNode(...)` instead of loading it again.
2. Print the names of the data nodes. Remove duplicates with `slicer.mrmlScene.RemoveNode(node)`.
3. Call `saveScene` once, with the output path exactly as the user gave it. You don't need `saveNode` for each node.

These do NOT exist: `slicer.util.SaveScene`, `slicer.util.saveSceneAs`, `slicer.util.writeSceneToMrbFile`, `ExportSceneAsMrb`, `slicer.mrmlScene.GetActiveSegmentation`. Never create the `.mrb` with `write_text_file`. It must be a zip archive.

```python
import os, zipfile
v = slicer.util.loadVolume(volPath)
v.SetName("MyVolume")
seg = slicer.util.loadSegmentation(segPath)
seg.SetName("MySegmentation")
print([n.GetName() for n in slicer.util.getNodesByClass("vtkMRMLVolumeNode") + slicer.util.getNodesByClass("vtkMRMLSegmentationNode")])
ok = slicer.util.saveScene(outPath)   # outPath ends with .mrb
print(ok, os.path.exists(outPath), zipfile.ZipFile(outPath).namelist() if os.path.exists(outPath) else None)
```

Before replying, confirm that each requested name appears exactly once and that the archive contains a `.mrml` file plus one data file per node.
