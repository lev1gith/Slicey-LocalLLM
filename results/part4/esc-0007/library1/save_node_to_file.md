---
description: Use when the user wants one node (volume, label map, segmentation, model or markups) written to a file on disk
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
- Load, rename and save in one script. Variables like `node` do not survive between calls.
- If a script failed after the load step ran, do not load again. That makes a duplicate node. Get the existing node with `slicer.util.getNode("MyVolume")`.
- Do not write the file yourself with `write_text_file`, `open()`, `json` or VTK writers. The result would not be a valid Slicer file. You also don't need to read the input file first.
- Use the output path exactly as the user gave it.

```python
import os
node = slicer.util.loadVolume(path)   # or loadMarkups, loadSegmentation, loadModel
node.SetName("MyVolume")
ok = slicer.util.saveNode(node, outPath)
print(ok, node.GetClassName(), os.path.exists(outPath),
      os.path.getsize(outPath) if os.path.exists(outPath) else 0,
      [n.GetName() for n in slicer.util.getNodesByClass(node.GetClassName())])
```

Report success only if `ok` is `True`, the file size is above zero, and exactly one node has the requested name. A saved NRRD may be much smaller than the input because Slicer compresses it by default. That is normal.
