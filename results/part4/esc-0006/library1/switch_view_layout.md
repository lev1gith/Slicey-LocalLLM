---
description: Use when the user wants to change the Slicer view layout (four-up, conventional, one slice view, one 3D view, tabbed, etc.) or asks which layout is active
category: view
sources: esc-0001
---
Get the layout manager with `lm = slicer.app.layoutManager()`. Each built-in layout is an integer constant on `slicer.vtkMRMLLayoutNode`, named `SlicerLayout...View`. Switch layouts with `lm.setLayout(constant)`. Read the active layout from `lm.layout`. It is an int attribute, not a method, so never write `lm.layout()` and never loop over it.

Always pass the constant, never a string. Map the layout the user names to `slicer.vtkMRMLLayoutNode.<Name>`. Single views are `SlicerLayoutOneUp<Red|Yellow|Green>SliceView` and `SlicerLayoutOneUp3DView`. Other common ones are `SlicerLayoutFourUpView`, `SlicerLayoutConventionalView` and `SlicerLayoutTabbed3DView`. If you are not sure of a name, list the constants once with a single filtered `dir()` call.

These do NOT exist: `lm.currentLayout()`, `lm.setActiveLayout`, `lm.layout().GetName()`, `layout.setWidgetOrder`, and `lm.setLayout('SomeName')` with a string. Don't write a custom layout XML if a built-in constant already fits. Never write `try:` without an `except` block.

```python
lm = slicer.app.layoutManager()
wanted = slicer.vtkMRMLLayoutNode.SlicerLayoutFourUpView
lm.setLayout(wanted)
slicer.app.processEvents()
print(lm.layout, wanted, lm.layout == wanted)
# list names: print([c for c in dir(slicer.vtkMRMLLayoutNode) if c.startswith('SlicerLayout')])
```

Before replying, check that the printed `lm.layout` matches the constant you set. Then tell the user which layout is now active.
