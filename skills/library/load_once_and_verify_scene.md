---
description: Use for any request that loads data, so the scene holds exactly the requested nodes and the reply describes what actually happened
category: load
sources: 01, 03, 05, 06
---
Run the loader one time and print the new node's name and class. Once the printout shows what the user wanted, stop calling tools and answer.

- **Don't use file tools to load data.** Don't open input files with `read_text_file` or `open()`, and don't write `.txt` or `.json` files. Text files add nothing to the scene, and input folders are read-only.
- **Each loader run adds another copy**, named like `MyVolume_2`. If a script loaded the file but then failed on a later line, or finished without printing anything, don't load again. Run only a listing script like the one below.
- **Don't clear the scene** unless the user asks for it.
- **Report only what the listing shows.** The user usually expects exactly one node per loaded file.

```python
nodes = slicer.util.getNodesByClass('vtkMRMLVolumeNode')
print([(n.GetName(), n.GetID()) for n in nodes])
# remove an accidental duplicate:
# slicer.mrmlScene.RemoveNode(duplicateNode)
```

For models, list `vtkMRMLModelNode`. Every scene already contains the slice-plane models, so look at the names. For markups, list `vtkMRMLMarkupsNode`.
