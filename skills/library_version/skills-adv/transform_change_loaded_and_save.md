---
description: Use when the user wants a transform loaded from a file changed and saved again: more translation (mm along R, A or S) added to the loaded transform node itself while the rest of the transform is kept, and the changed transform saved to a new file (.h5, .tfm)
category: transform
sources: 296
---
Script 1 only loads: `t = slicer.util.loadTransform(path)` and prints `LOADED`. Then send this script once; change only the two settings at the top.

```python
# script 2: send after the LOADED line; t is the transform loaded in script 1
import numpy as np
add_translation = (0.0, 0.0, 5.0)                    # mm added along R, A, S; 5 mm more along S = (0.0, 0.0, 5.0)
save_path = r'C:\data\out\changed.h5'
M = slicer.util.arrayFromTransformMatrix(t)          # 4x4 matrix; the last column is the translation R, A, S
M[0, 3] = M[0, 3] + add_translation[0]
M[1, 3] = M[1, 3] + add_translation[1]
M[2, 3] = M[2, 3] + add_translation[2]
slicer.util.updateTransformMatrixFromArray(t, M)     # changes the loaded node itself; no new node
print('SAVED', slicer.util.saveNode(t, save_path))
print('DONE', t.GetName(), 'translation now', slicer.util.arrayFromTransformMatrix(t)[:3, 3].tolist())
```

When `SAVED True` and `DONE` are printed the task is finished: reply; never run the script twice (the translation would be added twice) and never load the file again.

These do NOT exist: `t.SetTranslation`, `t.Translate`, `t.SetMatrix`, `slicer.util.saveTransform`, `slicer.util.arrayFromTransform`.
