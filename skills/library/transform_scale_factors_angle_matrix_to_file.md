---
description: Use when the user wants numbers read out of a linear transform (loaded from a file such as .tfm or .h5, or existing in the scene): its scale factors along the R, A and S axes, its rotation angle in degrees, its translation, or its 4x4 matrix written to a text file (four lines with four numbers each), also a transform file converted to another format (ITK text format .tfm, .h5)
category: transform
sources: 284, 285
---
Script 1 only loads: `t = slicer.util.loadTransform(path)` and prints `LOADED`. Then send this script once; change only the settings at the top.

```python
# script 2: send after the LOADED line
import numpy as np
write = 'scale'                 # 'scale' = the three scale factors R, A, S; 'angle' = rotation angle in degrees; 'translation' = R, A, S shift; 'matrix' = the 4x4 matrix, four lines with four numbers
output_path = r'C:\data\out\values.txt'
save_transform_path = None      # r'C:\data\out\copy.tfm' = also save the transform itself to this file (.tfm = ITK text format, .h5)

M = slicer.util.arrayFromTransformMatrix(t)        # 4x4 matrix as Slicer shows it (RAS, transform to parent)
scales = np.linalg.norm(M[:3, :3], axis=0)         # scale factors along R, A, S (scaling first, then rotation)
R = M[:3, :3] / scales                             # the rotation without the scaling
angle = float(np.degrees(np.arccos(np.clip((np.trace(R) - 1) / 2, -1, 1))))
translation = M[:3, 3]
if write == 'matrix':
    np.savetxt(output_path, M, fmt='%.6f')
else:
    values = {'scale': scales.tolist(), 'angle': [angle], 'translation': translation.tolist()}[write]
    with open(output_path, 'w') as f:
        f.write(', '.join(str(round(float(x), 4)) for x in values))
if save_transform_path:
    print('SAVED', slicer.util.saveNode(t, save_transform_path))
print('DONE', write, 'written to', output_path, '| scale factors R A S', scales.round(4).tolist(), '| rotation angle deg', round(angle, 3), '| translation', translation.round(3).tolist())
```

When `DONE` is printed the file is written and the task is finished: reply with the printed values; never run the script twice and never load the file again. A transform is saved only with `slicer.util.saveNode(t, path)`; the file extension chooses the format.

These do NOT exist: `import itk`, `t.SaveAs`, `t.GetScale()`, `t.GetMatrix()`, `slicer.util.saveTransform`, `slicer.util.arrayFromTransform`, `t.GetOrientation()`.
