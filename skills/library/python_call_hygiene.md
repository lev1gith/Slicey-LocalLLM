---
description: Use for every run_python_in_slicer call, to avoid wasted calls from syntax errors, made-up imports and lost state
category: load
sources: 01, 03, 05, 06
---
Every failed call wastes time, so make each script correct before sending it.

- Send complete code. Close every bracket and indent the body of every `if`, `for` and `with`. A cut-off script fails with a SyntaxError and does nothing.
- `slicer`, `vtk`, `qt` and `ctk` can be imported. Don't import modules you invented. A `ModuleNotFoundError` means the module does not exist, so don't try it again.
- Read hints in error messages. `Did you mean: 'loadNodeFromFile'?` gives you the real name. If you're unsure a function exists, list candidates once, e.g. `print([f for f in dir(slicer.util) if f.startswith('load')])`, instead of guessing again.
- Imports and variables from earlier calls may be gone. Repeat needed imports in each script, and look up existing nodes with `slicer.util.getNode("MyVolume")` or `slicer.util.getNodesByClass(...)`.
- Only `print(...)` output comes back. A bare expression on the last line shows nothing.
- Keep each script small: do one step, print a check, stop.
