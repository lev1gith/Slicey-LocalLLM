# Slicey chat - 2026-12-17 21:34:52

## You

Set the Slicer layout to `SlicerLayoutOneUpRedSliceView`, so that only the Red slice view is shown.

### Tool call: run_python_in_slicer

```json
{
  "code": "lm = slicer.app.layoutManager()\nlm.setLayout(slicer.vtkMRMLLayoutNode.SlicerLayoutOneUpRedSliceView)\nslicer.app.processEvents()\n__execResult = {\"layout\": lm.layout, \"expected\": slicer.vtkMRMLLayoutNode.SlicerLayoutOneUpRedSliceView}"
}
```

**Result of run_python_in_slicer:**

```json
{"stdout": "", "stderr": "", "success": true, "error": null, "result": {"layout": 6, "expected": 6}}
```

## Slicey

I set the Slicer layout to `SlicerLayoutOneUpRedSliceView` (layout ID 6), so only the Red slice view is shown now. Slicer reports the active layout as ID 6, which confirms it.
