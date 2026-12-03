# Slicey chat - 2026-12-02 23:00:48

## You

Create a line markup named `50 mm Test Line` with endpoints at RAS coordinates (0, 0, 0) mm and (30, 40, 0) mm.

### Tool call: run_python_in_slicer

```json
{
  "code": "nodes = slicer.util.getNodesByClass('vtkMRMLMarkupsLineNode')\nprint([(n.GetName(), n.GetID()) for n in nodes])"
}
```

**Result of run_python_in_slicer:**

```json
{"stdout": "[]\n", "stderr": "", "success": true, "error": null, "result": null}
```

### Tool call: run_python_in_slicer

```json
{
  "code": "line = slicer.mrmlScene.AddNewNodeByClass('vtkMRMLMarkupsLineNode', '50 mm Test Line')\nline.AddControlPoint([0, 0, 0])\nline.AddControlPoint([30, 40, 0])\np = [0]*3; line.GetNthControlPointPositionWorld(1, p)\nprint(line.GetID(), line.GetName(), line.GetNumberOfControlPoints(), p, line.GetLineLengthWorld())"
}
```

**Result of run_python_in_slicer:**

```json
{"stdout": "vtkMRMLMarkupsLineNode1 50 mm Test Line 2 [30.0, 40.0, 0.0] 50.0\n", "stderr": "", "success": true, "error": null, "result": null}
```

### Tool call: run_python_in_slicer

```json
{
  "code": "nodes = slicer.util.getNodesByClass('vtkMRMLMarkupsLineNode')\nprint([(n.GetName(), n.GetClassName(), n.GetNumberOfControlPoints()) for n in nodes])"
}
```

**Result of run_python_in_slicer:**

```json
{"stdout": "[('50 mm Test Line', 'vtkMRMLMarkupsLineNode', 2)]\n", "stderr": "", "success": true, "error": null, "result": null}
```

## Slicey

[('50 mm Test Line', 'vtkMRMLMarkupsLineNode', 2)]
