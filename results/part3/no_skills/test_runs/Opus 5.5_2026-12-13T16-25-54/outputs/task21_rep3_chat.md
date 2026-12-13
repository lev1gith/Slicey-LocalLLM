# Slicey chat - 2026-12-13 16:30:45

## You

Create an angle markup named `Right Angle Test` with points at RAS coordinates (1, 0, 0), (0, 0, 0), and (0, 1, 0) mm, in that order.

### Tool call: run_python_in_slicer

```json
{
  "code": "n = slicer.mrmlScene.AddNewNodeByClass(\"vtkMRMLMarkupsAngleNode\", \"Right Angle Test\")\nfor p in [(1,0,0),(0,0,0),(0,1,0)]:\n    n.AddControlPoint(vtk.vector3d(*p))\npts=[n.GetNthControlPointPositionWorld(i) for i in range(n.GetNumberOfControlPoints())]\n__execResult={\"id\":n.GetID(),\"name\":n.GetName(),\"pts\":[list(p) for p in pts],\"angle\":n.GetAngleDegrees()}"
}
```

**Result of run_python_in_slicer:**

```json
{"stdout": "", "stderr": "", "success": false, "error": "Traceback (most recent call last):\n  File \"/Applications/3D Slicer 5.13.0 2026-10-30.app/Contents/Extensions-35439/Sandbox/lib/Slicer-5.13/qt-scripted-modules/SliceyLib/PythonExecutor.py\", line 117, in executeInProcess\n    exec(code, execGlobals)\n  File \"<string>\", line 3, in <module>\nAttributeError: module 'vtk' has no attribute 'vector3d'\n", "result": null}
```

### Tool call: run_python_in_slicer

```json
{
  "code": "nodes=[x for x in slicer.util.getNodesByClass(\"vtkMRMLMarkupsAngleNode\") if x.GetName()==\"Right Angle Test\"]\nfor x in nodes[1:]: slicer.mrmlScene.RemoveNode(x)\nn=nodes[0]\nn.RemoveAllControlPoints()\nfor p in [(1,0,0),(0,0,0),(0,1,0)]:\n    n.AddControlPoint(p)\npts=[n.GetNthControlPointPositionWorld(i) for i in range(n.GetNumberOfControlPoints())]\n__execResult={\"count\":len(nodes),\"id\":n.GetID(),\"pts\":[list(p) for p in pts],\"angle\":n.GetAngleDegrees()}"
}
```

**Result of run_python_in_slicer:**

```json
{"stdout": "", "stderr": "", "success": true, "error": null, "result": {"count": 1, "id": "vtkMRMLMarkupsAngleNode1", "pts": [[1.0, 0.0, 0.0], [0.0, 0.0, 0.0], [0.0, 1.0, 0.0]], "angle": 90.0}}
```

## Slicey

I created the angle markup **Right Angle Test** (`vtkMRMLMarkupsAngleNode1`) in your Slicer scene. Its points are at these RAS coordinates, in this order:

1. (1, 0, 0) mm
2. (0, 0, 0) mm, the vertex
3. (0, 1, 0) mm

Slicer measures the angle as **90.0°**.

My first try failed partway, after the node had already been created but before any points were added. I reused that node, so the scene has only one markup with this name.
