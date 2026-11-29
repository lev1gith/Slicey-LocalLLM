# Slicey chat - 2026-11-29 12:44:19

## You

Set the Slicer layout to `SlicerLayoutFourUpView`, the four-view arrangement containing the Red, Yellow, Green, and 3D views.

### Tool call: run_python_in_slicer

```json
{
  "code": "lm = slicer.app.layoutManager()\nlm.setLayout(slicer.vtkMRMLLayoutNode.SlicerLayoutFourUpView)\nprint(lm.layout == slicer.vtkMRMLLayoutNode.SlicerLayoutFourUpView, lm.layout)"
}
```

**Result of run_python_in_slicer:**

```json
{"stdout": "True 3\n", "stderr": "", "success": true, "error": null, "result": null}
```

## Slicey

I switched the Slicer layout to Four-Up, and a check afterwards confirmed it took effect (layout ID 3). Your window now shows the Red, Yellow and Green slice views and the 3D view in a 2×2 grid.
