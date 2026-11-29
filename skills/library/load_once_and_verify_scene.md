---
description: Use for any loading request, so the scene ends up with exactly the nodes the user asked for and the reply reports what really happened
category: load
sources: 01, 03, 05, 06
---
When the user asks to load one thing, they usually expect exactly one new data node and nothing else.

- **Load inside Slicer, not with file tools.** `read_text_file` and `write_text_file` never add anything to the scene. Don't read binary files (volumes, DICOM, STL) as text. Never overwrite the input file and don't create placeholder files. Input folders may be read-only.
- **Load each file only once.** If a script loaded the file and then failed on a later line, the node already exists. Don't rerun the whole script. Find the node and continue.
- **Don't clear the scene** unless the user asks. `slicer.mrmlScene.Clear()` deletes the user's data.
- **Verify before replying.** List the data nodes and confirm their names, classes and count. Report only what this listing shows.

```python
nodes = slicer.util.getNodesByClass('vtkMRMLModelNode')
print([(n.GetName(), n.GetID()) for n in nodes])
# remove an accidental duplicate:
# slicer.mrmlScene.RemoveNode(duplicateNode)
```

For volumes, list `vtkMRMLVolumeNode`. For markups, list `vtkMRMLMarkupsNode`. Every scene has some built-in models, such as the slice-plane models, so compare names rather than the total count.
