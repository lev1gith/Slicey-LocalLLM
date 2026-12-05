# Slicey chat - 2026-12-05 03:40:19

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

### Tool call: run_python_in_slicer

```json
{
  "code": "nodes = slicer.util.getNodesByClass(\"vtkMRMLMarkupsLineNode\")\nprint([(n.GetName(), n.GetNumberOfControlPoints()) for n in nodes])"
}
```

**Result of run_python_in_slicer:**

```json
{"stdout": "[('50 mm Test Line', 2)]\n", "stderr": "", "success": true, "error": null, "result": null}
```

## Slicey

The line markup named `50 mm Test Line` has been successfully created with endpoints at RAS coordinates (0, 0, 0) mm and (30, 40, 0) mm. Here are the details:

- **Name:** `50 mm Test Line`
- **Number of control points:** 2

The line is ready to use in your Slicer scene!
