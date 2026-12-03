# Slicey chat - 2026-12-03 16:18:04

## You

Create a line markup named `50 mm Test Line` with endpoints at RAS coordinates (0, 0, 0) mm and (30, 40, 0) mm.

### Tool call: run_python_in_slicer

```json
{
  "code": "line = slicer.mrmlScene.AddNewNodeByClass(\"vtkMRMLMarkupsLineNode\", \"50 mm Test Line\")\nline.AddControlPoint([0.0, 0.0, 0.0])\nline.AddControlPoint([30.0, 40.0, 0.0])\np = [0]*3; line.GetNthControlPointPositionWorld(1, p)\nprint(line.GetID(), line.GetName(), line.GetNumberOfControlPoints(), p, line.GetLineLengthWorld())"
}
```

**Result of run_python_in_slicer:**

```json
{"stdout": "vtkMRMLMarkupsLineNode1 50 mm Test Line 2 [30.0, 40.0, 0.0] 50.0\n", "stderr": "", "success": true, "error": null, "result": null}
```

## Slicey

The line markup named `50 mm Test Line` has been created with endpoints at RAS coordinates (0, 0, 0) mm and (30, 40, 0) mm. The length of the line is **50.0 mm**.

Here are the details printed by Slicer:
- Node ID: `vtkMRMLMarkupsLineNode1`
- Name: `50 mm Test Line`
- Number of control points: `2`
- Second endpoint coordinates: `[30.0, 40.0, 0.0]`
- Line length: `50.0` mm.

The line is now visible in the Slicer scene.
