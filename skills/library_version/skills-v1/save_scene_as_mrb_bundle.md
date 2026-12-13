---
description: Use when the user wants the whole Slicer scene saved as a scene bundle (.mrb) or an .mrml scene file
category: export
sources: 34
---
Save the whole scene with `slicer.util.saveScene(path)`. It returns `True` on success. With a `.mrb` path, Slicer writes a single zip archive that holds the `.mrml` scene file and all data files. First load and name every node the user wants, then save once.

These do NOT exist: `slicer.util.SaveScene` (capital S), `slicer.util.saveSceneAs`, `slicer.util.writeSceneToMrbFile`, `slicer.vtkMRMLScene.GetActiveScene()`, `slicer.getCurrentScene()`. The scene object is `slicer.mrmlScene`, but `saveScene` needs only the path. Never make the `.mrb` with `write_text_file`. A text file is not a zip archive.

```python
import os, zipfile
ok = slicer.util.saveScene(outPath)   # outPath ends with .mrb
print(ok, os.path.exists(outPath), os.path.getsize(outPath) if os.path.exists(outPath) else 0)
print(zipfile.ZipFile(outPath).namelist())
```

Before replying, confirm the archive listing has a `.mrml` file and a data file for each node the user wanted included.
