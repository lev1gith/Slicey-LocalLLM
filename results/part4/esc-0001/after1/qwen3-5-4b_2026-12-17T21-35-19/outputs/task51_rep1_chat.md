# Slicey chat - 2026-12-17 21:35:33

## You

Set the Slicer layout to `SlicerLayoutOneUpRedSliceView`, so that only the Red slice view is shown.

### Tool call: run_python_in_slicer

```json
{
  "code": "lm = slicer.app.layoutManager()\nwanted = slicer.vtkMRMLLayoutNode.SlicerLayoutOneUpRedSliceView\nlm.setLayout(wanted)\nslicer.app.processEvents()\nprint(lm.layout, wanted, lm.layout == wanted)"
}
```

**Result of run_python_in_slicer:**

```json
{"stdout": "6 6 True\n", "stderr": "", "success": true, "error": null, "result": null}
```

## Slicey

Successfully set Slicer to show only the Red slice view. The layout manager now reports:
- Current layout: 6 (`SlicerLayoutOneUpRedSliceView`)
- Layout matches expected value: True
