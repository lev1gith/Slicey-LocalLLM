# Slicey chat - 2026-11-29 12:40:46

## You

Create a line markup named `50 mm Test Line` with endpoints at RAS coordinates (0, 0, 0) mm and (30, 40, 0) mm.

### Tool call: run_python_in_slicer

```json
{
  "code": "n = slicer.mrmlScene.AddNewNodeByClass(\"vtkMRMLMarkupsLineNode\", \"50 mm Test Line\")\nn.AddControlPoint(vtk.vtkVector3d(0,0,0))\nn.AddControlPoint(vtk.vtkVector3d(30,40,0))\np0=[0]*3;p1=[0]*3\nn.GetNthControlPointPositionWorld(0,p0);n.GetNthControlPointPositionWorld(1,p1)\n__execResult={\"id\":n.GetID(),\"name\":n.GetName(),\"p0\":p0,\"p1\":p1,\"length\":n.GetLineLengthWorld()}"
}
```

**Result of run_python_in_slicer:**

```json
{"stdout": "", "stderr": "", "success": true, "error": null, "result": {"id": "vtkMRMLMarkupsLineNode1", "name": "50 mm Test Line", "p0": [0, 0, 0], "p1": [30.0, 40.0, 0.0], "length": 50.0}}
```

## Slicey

I created a line markup named **50 mm Test Line** (`vtkMRMLMarkupsLineNode1`) in your scene:

- **Point 1:** RAS (0, 0, 0) mm
- **Point 2:** RAS (30, 40, 0) mm
- **Length:** 50.0 mm, which matches the name
