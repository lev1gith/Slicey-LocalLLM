---
description: Use when the user wants a dataset from Slicer's built-in Sample Data module downloaded and loaded into the scene, optionally with a specific node name
category: load
sources: esc-0012
---
Sample Data datasets are downloaded by name. They are not files on disk, so don't search for them with `os.path` or in the Slicer install folder, and don't use `slicer.util.loadVolume`. Use the Sample Data module logic instead. It downloads the dataset and returns the loaded node. If the user wants a specific name, set it with `SetName`.

`import SampleData` works directly. These do NOT work: `slicer.modules.sampledata.logic()`, `slicer.util.downloadSample`, `import slicer.modules.sampledata`.

```python
import SampleData
vol = SampleData.SampleDataLogic().downloadSample('CTChest')
vol.SetName('MyVolume')
print(vol.GetName(), vol.GetClassName(), vol.GetID(), vol.GetImageData().GetDimensions())
print([n.GetName() for n in slicer.util.getNodesByClass('vtkMRMLVolumeNode')])
```

Sample names are case-sensitive and contain no spaces. If a name is rejected, list the valid names once and pick the matching one. `slicer.modules.sampleDataSources` is a dict keyed by **category**, not by sample name. Each value is a list of sources, and each source has a `sampleName` attribute:

```python
for cat, srcs in slicer.modules.sampleDataSources.items():
    print(cat, [s.sampleName for s in srcs])
```

Downloading is slow, so call `downloadSample` only once. If a later line fails, get the existing node with `slicer.util.getNode(...)` instead of downloading again. Before replying, check that exactly one volume has the requested name and that its image dimensions are non-zero.
