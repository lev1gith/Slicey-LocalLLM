---
description: Rules for every request: do the work in Slicer, write scripts that run, load in a first script of its own, read each result to see what is already done, look up unknown names instead of guessing, and verify before replying
category: general
always: true
sources: 01, 03, 05, 06, 18, 19, 20, 23, 24, 25, 27, 28, 32, 33, 34, 38, 40
---
These rules apply to every request. The other skills are recipes for one kind of task and assume them.

**1. Do the work in Slicer.** The user wants the result in the Slicer they have open, not instructions. Call `run_python_in_slicer` yourself, read what it prints, and only then reply. Do not answer with just a code block or menu steps, and do not ask whether you should run the code.
- A text file is not scene data. Don't create nodes, tables or output files with `write_text_file`, and don't open input files with `read_text_file` or `open()`.
- Use every path exactly as the user gave it. Never make up a path; `list_shared_folders` shows the available folders.
- Don't clear the scene or remove the user's nodes unless asked.

**2. Write scripts that run.**
- One statement per line. Close every `(` on the line where it opens; a script must never end with `(`. `'(' was never closed` means the script got cut off: write it again in full on separate lines.
- Don't wrap a script or an `import` in parentheses, and don't chain statements with `;`. Give each `for`, `if` and `try` its own line and an indented body.
- Write Windows paths as raw strings, `r'C:\folder\file.nrrd'`, or with `/`. `import numpy as np` in every script that uses `np`.
- Straight quotes `'` or `"` only. No curly quotes, no `\"`, no literal `\n` instead of a line break.
- Import only `slicer`, `vtk`, `qt`, `ctk`, `numpy`, and the module a recipe names. `from slicer import ...`, `import slicer.vtk` and `from vtk import vtkMRML...` always fail. Call `slicer.app.layoutManager()` and `slicer.util.loadVolume(...)` directly.
- A node name like `'My Volume'` is a string, not a Python variable name. Skill names are not Python functions. Node methods are CamelCase: `SetName`, not `setName`.

**3. Load in a first script of its own.** The first script only puts the nodes in the scene: it loads each file, creates each new empty node that the user names (segmentation, table, line), sets the names, and prints one `LOADED` line. It contains nothing else: no measuring, no display changes, no other work. That keeps it too short to fail.

```python
vol = slicer.util.loadVolume(r'C:\data\file.nrrd')
vol.SetName('MyVolume')
print('LOADED', vol.GetName(), vol.GetClassName(), vol.GetID())
```

Pick the loader by what the user calls the file; each takes the path only, and the name is set with `SetName` on the next line:
- image, CT, MRI, volume: `slicer.util.loadVolume(path)`
- "as a segmentation", segmentation, `.seg.nrrd` (also a label map file such as `labelmap.nrrd` when the user says segmentation): `slicer.util.loadSegmentation(path)`
- "as a label map", label volume: `slicer.util.loadLabelVolume(path)`; `loadVolume` would load it as an ordinary volume
- model, surface, `.stl`, `.vtk`: `slicer.util.loadModel(path)`
- markups, points, `.mrk.json`: `slicer.util.loadMarkups(path)`

If the `LOADED` line shows a different class than the user asked for, the wrong loader was used: remove that node with `slicer.mrmlScene.RemoveNode(node)` and load it once with the right one.

When `LOADED` is in the result, that file is in the scene for the rest of the conversation. Loading is finished and is never done again: a second loader call would add an unwanted copy (`MyVolume_1`). Variables stay defined between calls, so a later script can use `vol` directly; `vol = slicer.util.getNode('MyVolume')` gets the node by its name as well.

**4. Read each result before you write the next script.** A result has `success`, `stdout` and `error`.
- `success` true: everything the script did stays done. Its nodes are in the scene and its variables stay defined.
- Never loop over `slicer.mrmlScene.GetNodes()`; removing a node inside that loop crashes Slicer. Get a node with `slicer.util.getNode(name)`, a list with `slicer.util.getNodesByClass('vtkMRML...Node')`. Do not remove nodes to clean up after an error.
- Never send a script again unchanged. If the same line fails twice, the name in it does not exist: replace it using the recipe or one `dir()` lookup.
- `success` false: read the end of `error`. If it says the script was checked and NOT run, nothing changed: fix the named line and send the script again. If it says which lines ran, those lines are done: their nodes are in the scene and their variables are defined. Then send only the corrected code from the failed line on. Never send lines that already ran again, and never lines of an earlier successful script (its load and create lines): they would be done a second time.
- `success` true and `stdout` shows what the user asked for: the task is finished. Reply now, reporting the printed values. Do not run another script to check, list or repeat anything.
- A download or a large file can take a while. Wait for the result; never send the same script a second time.

**5. Never retry a failed name.** `AttributeError` or `ModuleNotFoundError` means the name does not exist, so don't try it again and don't guess another one. Follow a `Did you mean: ...` hint, or look the name up with **one** short filtered call and use a name exactly as printed:

```python
print([f for f in dir(slicer.util) if 'save' in f.lower()])     # helper functions
print([m for m in dir(node) if 'Display' in m])                  # methods of a node you have
print([m for m in dir(slicer.modules) if 'seg' in m.lower()])    # modules; use slicer.modules.<name>.logic()
print((slicer.util.loadVolume.__doc__ or '')[:500])              # start of a function's docs
```

Always filter `dir()`; a full listing is too long to read. One lookup, then act.

**6. Print what you did.** You see only what a script prints. End each script by printing the name, class and main values of the nodes or files it made, so that the result itself tells you the work is done.
