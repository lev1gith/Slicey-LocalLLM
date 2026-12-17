---
description: Use for every run_python_in_slicer call, to avoid syntax errors, made-up names and lost state
category: load
sources: 01, 03, 05, 06, 19, 20, 25, 27, 28, 33, 34, 38, 40
---
Write short lines with one statement each, and close every `(` on the line where it opens. A script must never end with `(`. The error `'(' was never closed` means the script got cut off: write the full script again on separate lines rather than resending the same text.

- Python variable names have no spaces. A node name like `'My Volume'` is just a string: `vol = slicer.util.loadVolume(path)`, then `vol.SetName('My Volume')`.
- Don't wrap a script or an `import` in parentheses, and don't chain statements with `;`. Give each `for`, `if` and `try` its own line and an indented body.
- Use straight quotes `'` or `"` only. No curly quotes, no `\"`, and no literal `\n` instead of a real line break.
- Import only `slicer`, `vtk`, `qt` and `ctk`. These fail: `from slicer import layoutManager`, `from Slicer import util`, `import slicer.vtk`. Call `slicer.app.layoutManager()` and `slicer.util.loadVolume(...)` directly.
- Skill names are not Python functions. Copy file paths exactly as the user gave them.
- `AttributeError` or `ModuleNotFoundError` means the name does not exist, so don't try it again. Follow any `Did you mean: ...` hint, or print a filtered listing once, e.g. `print([f for f in dir(slicer.util) if 'load' in f])`.
- Every call starts with no variables from earlier calls. Look nodes up by name instead of loading them again.
- You see only what the script prints, so `print(...)` the results you need.

```python
for n in slicer.util.getNodesByClass('vtkMRMLVolumeNode'):
    print(n.GetName(), n.GetClassName())
```
