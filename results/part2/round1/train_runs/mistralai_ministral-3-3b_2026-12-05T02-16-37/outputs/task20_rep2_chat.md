# Slicey chat - 2026-12-05 03:10:21

## You

Create a line markup named `50 mm Test Line` with endpoints at RAS coordinates (0, 0, 0) mm and (30, 40, 0) mm.

### Tool call: run_python_in_slicer

```json
{
  "code": "line = slicer.mrmlScene.AddNewNodeByClass(\"vtkMRMLMarkupsLineNode\", \"50 mm Test Line\")\nline.AddControlPoint([0.0, 0.0, 0.0])\nline.AddControlPoint([30.0, 40.0, 0.0])\nprint(line.GetName(), line.GetNumberOfControlPoints())"
}
```

**Result of run_python_in_slicer:**

```json
{"stdout": "50 mm Test Line 2\n", "stderr": "", "success": true, "error": null, "result": null}
```

## Slicey

The line markup named `50 mm Test Line` has been created with two control points at the specified RAS coordinates. Here is a summary of the node:

- **Name:** `50 mm Test Line`
- **Number of Control Points:** 2

You can verify it in Slicer's scene by checking the Markups module or the list of nodes. Would you like to measure its length or adjust anything else?
