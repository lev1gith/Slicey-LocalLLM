# Slicey chat - 2026-12-10 22:46:10

## You

Create a Markups point list named `Target Point` with one point at RAS coordinate (5, 10, 15) mm.

### Tool call: run_python_in_slicer

```json
{
  "code": "pts = slicer.mrmlScene.AddNewNodeByClass(\"vtkMRMLMarkupsFiducialNode\", \"Target Point\")\npts.AddControlPoint([5, 10, 15])\n\n# Verify the node was created correctly\nnodes = slicer.util.getNodesByClass(\"vtkMRMLMarkupsFiducialNode\")\nfor n in nodes:\n    if n.GetName() == \"Target Point\":\n        p = [0]*3\n        pts.GetNthControlPointPositionWorld(0, p)\n        print(pts.GetID(), pts.GetName(), pts.GetNumberOfControlPoints(), p)"
}
```

**Result of run_python_in_slicer:**

```json
{"stdout": "vtkMRMLMarkupsFiducialNode1 Target Point 1 [5.0, 10.0, 15.0]\n", "stderr": "", "success": true, "error": null, "result": null}
```

## Slicey

Done. Created the markups fiducial node "Target Point" with one point at RAS coordinate (5, 10, 15) mm.
