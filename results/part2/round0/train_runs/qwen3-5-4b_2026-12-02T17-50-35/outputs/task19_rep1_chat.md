# Slicey chat - 2026-12-02 18:05:07

## You

Create a Markups point list named `Target Point` with one point at RAS coordinate (5, 10, 15) mm.

### Tool call: run_python_in_slicer

```json
{
  "code": "nodes = slicer.util.getNodesByClass(\"vtkMRMLMarkupsFiducialNode\")\nif not nodes:\n    pointList = slicer.mrmlScene.AddNewNodeByClass(\"vtkMRMLMarkupsFiducialNode\", \"Target Point\")\n    pointList.AddControlPoint([5.0, 10.0, 15.0])\n\n# Find the Target Point node (it's either the new one or from existing list)\nnodes = slicer.util.getNodesByClass(\"vtkMRMLMarkupsFiducialNode\")\ntargetPointNode = [n for n in nodes if \"Target Point\" in n.GetName()][0]\n\nprint(targetPointNode.GetID(), targetPointNode.GetName(), \n      targetPointNode.GetNumberOfControlPoints())\np = [0]*3; targetPointNode.GetNthControlPointPositionWorld(0, p)\nprint(p, targetPointNode.GetLineLengthWorld())"
}
```

**Result of run_python_in_slicer:**

```json
{"stdout": "vtkMRMLMarkupsFiducialNode1 Target Point 1\n", "stderr": "", "success": false, "error": "Traceback (most recent call last):\n  File \"/Applications/3D Slicer 5.13.0 2026-10-30.app/Contents/Extensions-35439/Sandbox/lib/Slicer-5.13/qt-scripted-modules/SliceyLib/PythonExecutor.py\", line 117, in executeInProcess\n    exec(code, execGlobals)\n  File \"<string>\", line 13, in <module>\nAttributeError: 'MRMLCorePython.vtkMRMLMarkupsFiducialNode' object has no attribute 'GetLineLengthWorld'\n", "result": null}
```

### Tool call: run_python_in_slicer

```json
{
  "code": "nodes = slicer.util.getNodesByClass(\"vtkMRMLMarkupsFiducialNode\")\ntargetPointNode = [n for n in nodes if \"Target Point\" in n.GetName()][0]\n\nprint(targetPointNode.GetID(), targetPointNode.GetName(), \n      targetPointNode.GetNumberOfControlPoints())\np = [0]*3; targetPointNode.GetNthControlPointPositionWorld(0, p)\nprint(p)"
}
```

**Result of run_python_in_slicer:**

```json
{"stdout": "vtkMRMLMarkupsFiducialNode1 Target Point 1\n[5.0, 10.0, 15.0]\n", "stderr": "", "success": true, "error": null, "result": null}
```

## Slicey

Created successfully! The `Target Point` markups node has been added with one point at (5, 10, 15) mm in RAS coordinates:

- **Node class**: vtkMRMLMarkupsFiducialNode  
- **Name**: Target Point  
- **Number of points**: 1  
- **Point position**: [5.0, 10.0, 15.0] mm
