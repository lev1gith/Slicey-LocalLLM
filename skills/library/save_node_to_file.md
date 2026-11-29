---
description: Use when the user wants a single node (volume, label map, segmentation, model or markups) written to a file on disk
category: export
sources: 36, 39
---
Save one node with `slicer.util.saveNode(node, path)`. It returns `True` on success. Slicer chooses the format from the file extension:
- volumes: `.nrrd`, `.nii.gz`, `.mha`
- segmentations: `.seg.nrrd`
- models: `.stl`, `.obj`, `.vtk`
- markups: `.mrk.json`

These do NOT exist, so never call them: `slicer.util.saveData`, `slicer.util.saveVRML`, `slicer.util.saveMarkupToJson`, `slicer.util.saveMRKToJson`, `node.SaveToJSONFile`, `vtk.vtkNRRDReader`, `vtkNRRDSaver`. Don't build the file yourself with raw VTK readers or writers or with `json`.

Always write the file from inside Slicer. `write_text_file` only writes plain text. It cannot export a node, and a file it makes is not a valid volume or markups file. Save only into a folder you can write to.

The load functions take just the path. Their second argument is a properties dict, not a name. Passing a string causes `'str' object does not support item assignment`. Set the name afterwards with `SetName`.

```python
import os
node = slicer.util.loadVolume(path)   # or loadMarkups, loadSegmentation, loadModel
node.SetName("MyVolume")
ok = slicer.util.saveNode(node, outPath)
print(ok, node.GetClassName(), os.path.exists(outPath),
      os.path.getsize(outPath) if os.path.exists(outPath) else 0)
```

Tell the user it worked only if `ok` is `True` and the file exists with a size above zero. A saved NRRD can be much smaller than the original, because Slicer compresses it by default.
