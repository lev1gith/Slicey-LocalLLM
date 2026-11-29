# Slicey chat - 2026-11-29 12:40:38

## You

Create a Markups point list named `Target Point` with one point at RAS coordinate (5, 10, 15) mm.

### Tool call: run_python_in_slicer

```json
{
  "code": "n = slicer.mrmlScene.AddNewNodeByClass(\"vtkMRMLMarkupsFiducialNode\", \"Target Point\")\nn.CreateDefaultDisplayNodes()\ni = n.AddControlPoint([5.0, 10.0, 15.0])\np=[0,0,0]; n.GetNthControlPointPositionWorld(i,p)\n__execResult={\"id\":n.GetID(),\"name\":n.GetName(),\"n\":n.GetNumberOfControlPoints(),\"label\":n.GetNthControlPointLabel(i),\"pos\":p}"
}
```

**Result of run_python_in_slicer:**

```json
{"stdout": "", "stderr": "", "success": true, "error": null, "result": {"id": "vtkMRMLMarkupsFiducialNode1", "name": "Target Point", "n": 1, "label": "Target Point-1", "pos": [5.0, 10.0, 15.0]}}
```

## Slicey

I created a Markups point list called **Target Point** in your open scene. It holds one point, labeled `Target Point-1`, at RAS (5, 10, 15) mm. I read the position back after placing it, and it matches.
