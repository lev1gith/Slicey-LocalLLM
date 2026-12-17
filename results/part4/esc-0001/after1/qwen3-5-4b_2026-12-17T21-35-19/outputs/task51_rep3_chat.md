# Slicey chat - 2026-12-17 21:36:14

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

Done. The Slicer layout has been set to **SlicerLayoutOneUpRedSliceView**. Only the Red slice view is now shown. The layout manager's current value (6) matches the requested constant.
