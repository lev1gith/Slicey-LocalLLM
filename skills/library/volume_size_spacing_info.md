---
description: Use when the user asks for the dimensions, size in voxels, voxel spacing, origin or intensity range of a volume or image, or wants such information written to a text file; also the physical size of the imaged region in mm (number of voxels times voxel spacing along each axis) with its volume in cm3, or image facts as a JSON file with keys such as dimensions, spacing, min, max and mean
category: measure
sources: 72, 394, 396
---
The number of voxels is on the image data, the spacing and origin are on the volume node. The node has no `GetDimensions()`.

```python
# script 2: send after the LOADED line of the loading script
vol = slicer.util.getNode('MyVolume')
dims = vol.GetImageData().GetDimensions()     # voxels along the three image axes
spacing = vol.GetSpacing()                    # mm per voxel along the same axes
arr = slicer.util.arrayFromVolume(vol)
text = 'Dimensions (voxels): %d x %d x %d\n' % dims
text += 'Spacing (mm): %.4g x %.4g x %.4g\n' % spacing
text += 'Intensity range: %s to %s\n' % (arr.min(), arr.max())
with open(r'C:\data\out\info.txt', 'w') as f:  # only if the user asked for a file
    f.write(text)
print('DONE', text)
```

Report the numbers exactly as printed; never round the spacing to whole numbers. When `DONE` is printed the answer is known (and the file is written): reply.

**Physical size in mm and volume in cm3, or the facts as a JSON file** (instead of the script above):

```python
# script 2: send after the LOADED line of the loading script
import json
vol = slicer.util.getNode('MyVolume')
dims = vol.GetImageData().GetDimensions()
spacing = vol.GetSpacing()
arr = slicer.util.arrayFromVolume(vol)
size_mm = [dims[0] * spacing[0], dims[1] * spacing[1], dims[2] * spacing[2]]      # voxels times spacing: size along R, A, S
facts = {'dimensions': list(dims), 'spacing': list(spacing), 'size_mm': size_mm, 'volume_cm3': size_mm[0] * size_mm[1] * size_mm[2] / 1000.0,
         'min': float(arr.min()), 'max': float(arr.max()), 'mean': float(arr.mean())}
wanted = ['size_mm', 'volume_cm3']        # the keys the user asked for, in the order asked
as_json = False                           # True: write a JSON object with the wanted keys; False: one line per key, numbers only
with open(r'C:\data\out\info.txt', 'w') as f:
    if as_json:
        json.dump({w: facts[w] for w in wanted}, f, indent=1)
    else:
        for w in wanted:
            f.write(' '.join(str(x) for x in (facts[w] if isinstance(facts[w], list) else [facts[w]])) + '\n')
print('DONE', [(w, facts[w]) for w in wanted])
```

These do NOT exist: `vol.GetDimensions()`, `vol.GetSize()`, `vol.GetVoxelSize()`, `slicer.util.getVolumeInfo`.
