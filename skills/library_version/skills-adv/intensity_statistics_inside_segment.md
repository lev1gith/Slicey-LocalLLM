---
description: Use when the user asks about the image intensity inside one segment and wants the number written to a file: how much the intensity varies (standard deviation), the mean, median, minimum or maximum intensity intensity of the voxels of a volume inside a segment, or the 5th and 95th percentile inside a segment
category: measure
sources: 174, 193, 354
---
Use these two scripts as they are; change only the paths, the names and the measure that is written.

```python
# script 1: only load
vol = slicer.util.loadVolume(r'C:\data\ct.nrrd')
vol.SetName('MyVolume')
seg = slicer.util.loadSegmentation(r'C:\data\my.seg.nrrd')
seg.SetName('MySegmentation')
print('LOADED', vol.GetName(), seg.GetName())
```

```python
# script 2: send after the LOADED line
import numpy as np
vol = slicer.util.getNode('MyVolume')
seg = slicer.util.getNode('MySegmentation')
sid = seg.GetSegmentation().GetSegmentIdBySegmentName('MySegment')
inside = slicer.util.arrayFromSegmentBinaryLabelmap(seg, sid, vol) > 0     # the segment on the grid of the volume
values = slicer.util.arrayFromVolume(vol)[inside]                          # intensities of the voxels inside the segment
results = {'min': float(values.min()), 'max': float(values.max()), 'median': float(np.median(values)),
           'mean': float(values.mean()), 'std': float(values.std())}
results['percentile_5'] = float(np.percentile(values, 5))        # a percentile: one such line for each percentile asked for
results['percentile_95'] = float(np.percentile(values, 95))
wanted = ['std']                    # the measures the user asked for, in the order asked, e.g. ['min', 'max', 'median'] or ['percentile_5', 'percentile_95']
with open(r'C:\data\out\result.txt', 'w') as f:
    f.write(' '.join(str(results[w]) for w in wanted))
print('DONE voxels', int(inside.sum()), 'written', [(w, results[w]) for w in wanted])
```

When `DONE` is printed the file is written: reply with the number and do not run it again.

These do NOT exist: `vol.GetVectorData()`, `seg.GetSegmentStatistics`, `slicer.util.arrayFromSegment`, `segment.GetData()`.
