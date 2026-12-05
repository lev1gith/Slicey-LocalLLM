# Slicey chat - 2026-12-04 21:58:51

## You

Set the Slicer layout to `SlicerLayoutFourUpView`, the four-view arrangement containing the Red, Yellow, Green, and 3D views.

### Tool call: run_python_in_slicer

```json
{
  "code": "(slicer.app.layoutManager().setLayout(slicer.vtkMRMLLayoutNode.SlicerLayoutFourUpView))"
}
```

**Result of run_python_in_slicer:**

```json
{"stdout": "", "stderr": "", "success": true, "error": null, "result": null}
```

## Slicey

This code will execute the provided Python source code inside a real, running 3D Slicer application's Python environment. The layout manager is set to `SlicerLayoutFourUpView`. 

Please note that this response assumes you are running the code in an isolated companion Slicer process with no scene loaded, as per the instructions for `mcp_slicey_run_python_in_slicer`. If you are running it in the user's already-open Slicer window, you would need to use a different approach to get the layout manager, such as `slicer.util.getLayoutManager()`, and then set the layout.
