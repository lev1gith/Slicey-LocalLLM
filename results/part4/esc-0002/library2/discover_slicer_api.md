---
description: Use when you are not sure a Slicer function, method, constant or module name exists, instead of guessing or retrying a failed name
category: load
sources: 18, 25, 38
---
Don't guess a name twice. Look it up with **one** short filtered call, then use a name exactly as printed.

```python
print([f for f in dir(slicer.util) if 'save' in f.lower()])     # helper functions
print([m for m in dir(node) if 'Display' in m])                  # methods of a node you have
print([c for c in dir(slicer.vtkMRMLSomeClass) if c.startswith('Prefix')])  # constants are class attributes
print([m for m in dir(slicer.modules) if 'seg' in m.lower()])    # modules; use slicer.modules.<name>.logic()
print((slicer.util.loadVolume.__doc__ or '')[:500])              # start of a function's docs
```

- Always filter `dir()`; a full listing is too long to read.
- One lookup, then act. Don't chain lookups.
