---
description: Use when the user wants statistics of every segment written to a file of their own layout: a tab-separated (tsv) or csv file with a header line and chosen columns (segment name, number of voxels, mean intensity), a JSON object with the segment names as keys (volume_mm3, mean), or the name of the segment with the highest (brightest) or lowest mean intensity of an image
category: measure
sources: 172, 357, 359, 360
---
Use these two scripts as they are; change only the paths, the names, `file_format`, `measures` and the file path.

```python
# script 1: only load
vol = slicer.util.loadVolume(r'C:\data\ct.nrrd')
vol.SetName('MyVolume')
seg = slicer.util.loadSegmentation(r'C:\data\my.seg.nrrd')
seg.SetName('MySegmentation')
print('LOADED', vol.GetName(), seg.GetName(), [seg.GetSegmentation().GetSegment(i).GetName() for i in seg.GetSegmentation().GetSegmentIDs()])
```

```python
# script 2: send after the LOADED line
import json
import numpy as np
vol = slicer.util.getNode('MyVolume')
seg = slicer.util.getNode('MySegmentation')
s = seg.GetSegmentation()
arr = slicer.util.arrayFromVolume(vol)
voxel_mm3 = float(np.prod(vol.GetSpacing()))
stats = {}                                           # segment name -> its measures
for sid in s.GetSegmentIDs():
    inside = slicer.util.arrayFromSegmentBinaryLabelmap(seg, sid, vol) > 0     # the segment on the grid of the volume
    values = arr[inside]
    stats[s.GetSegment(sid).GetName()] = {'voxels': int(inside.sum()), 'volume_mm3': float(inside.sum() * voxel_mm3),
                                          'mean': float(values.mean()), 'min': float(values.min()), 'max': float(values.max()),
                                          'median': float(np.median(values)), 'std': float(values.std())}

file_format = 'tsv'       # 'tsv': tab-separated, 'csv': comma-separated, 'json': JSON object, 'highest': only the segment with the highest first measure
measures = [('Voxels', 'voxels'), ('Mean', 'mean')]       # (column title or JSON key the user wants, measure from the list above), in the order asked
first_column = 'Segment'
header_line = True         # False: no header line, only one line per segment
with open(r'C:\data\out\result.tsv', 'w') as f:
    if file_format == 'json':
        json.dump({n: {title: stats[n][m] for title, m in measures} for n in stats}, f, indent=1)
    elif file_format == 'highest':
        best = max(stats, key=lambda n: stats[n][measures[0][1]])          # min(...) for the lowest
        f.write(best + '\n' + str(stats[best][measures[0][1]]) + '\n')
    else:
        sep = '\t' if file_format == 'tsv' else ','
        if header_line:
            f.write(sep.join([first_column] + [title for title, m in measures]) + '\n')
        for n in stats:
            f.write(sep.join([n] + [str(stats[n][m]) for title, m in measures]) + '\n')
print('DONE', file_format, [(n, [stats[n][m] for title, m in measures]) for n in stats])
```

When `DONE` is printed the file is written: reply with the printed values and do not run it again. A label map file loaded as a segmentation has the segments `Segment_1`, `Segment_2`, ...

These do NOT exist: `slicer.util.arrayFromSegment`, `seg.GetSegmentStatistics`, `segment.GetMean()`, `vol.GetVectorData()`. `pandas` is not installed.
