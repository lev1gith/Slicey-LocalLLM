# Slicey chat - 2026-12-05 01:01:57

## You

Create a line markup named `50 mm Test Line` with endpoints at RAS coordinates (0, 0, 0) mm and (30, 40, 0) mm.

### Tool call: run_python_in_slicer

```json
{
  "code": "line = slicer.mrmlScene.AddNewNodeByClass('vtkMRMLMarkupsLineNode', '50 mm Test Line')\nline.AddControlPoint([0.0, 0.0, 0.0])\nline.AddControlPoint([30.0, 40.0, 0.0])\nprint([(n.GetName(), n.GetClassName(), n.GetNumberOfControlPoints()) for n in slicer.util.getNodesByClass('vtkMRMLMarkupsLineNode')])"
}
```

**Result of run_python_in_slicer:**

```json
{"stdout": "[('50 mm Test Line', 'vtkMRMLMarkupsLineNode', 2)]\n", "stderr": "", "success": true, "error": null, "result": null}
```

## Slicey

[('50 mm Test Line', 'vtkMRMLMarkupsLineNode', 2)]
