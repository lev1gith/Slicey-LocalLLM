---
description: Use when the user wants one node (volume, label map, segmentation, model or markups) written or saved to a file on disk, such as a model saved as an OBJ or STL file
category: export
sources: 36, 39
---
Save any single node with `slicer.util.saveNode(node, path)`. It returns `True` on success. Use only this function. These do NOT exist: `slicer.util.saveMarkups`, `slicer.util.writeVolume`, `slicer.util.saveData`, `slicer.util.writeTextFile`, `node.SaveToJSONFile`, `vtkNRRDSaver`.

The file extension sets the format:
- volumes: `.nrrd`, `.nii.gz`, `.mha`
- segmentations: `.seg.nrrd`
- models: `.stl`, `.obj`, `.vtk`
- markups: `.mrk.json`

Rules:
- Load and rename in a first script; save in a second script that gets the node with `slicer.util.getNode`.
- Do not write the file yourself with `write_text_file`, `open()`, `json` or VTK writers. The result would not be a valid Slicer file. You also don't need to read the input file first.

```python
# script 1: only put the nodes in the scene
node = slicer.util.loadVolume(r'C:\data\file.nrrd')   # or loadMarkups, loadSegmentation, loadModel
node.SetName("MyVolume")
print('LOADED', node.GetName(), node.GetID())
```

```python
# script 2: send after the LOADED line; after an error fix and resend only this script
import os
node = slicer.util.getNode("MyVolume")
ok = slicer.util.saveNode(node, outPath)
print(ok, node.GetClassName(), os.path.exists(outPath),
      os.path.getsize(outPath) if os.path.exists(outPath) else 0,
      [n.GetName() for n in slicer.util.getNodesByClass(node.GetClassName())])
```

When `ok` is `True` and the file size is above zero, the task is finished: reply. A saved NRRD may be much smaller than the input because Slicer compresses it by default. That is normal.
