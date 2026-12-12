# Slicey chat - 2026-12-12 10:53:37

## You

Create a curve markup named `Benchmark Curve` passing through these RAS control points in order: (0, 0, 0), (10, 5, 0), (20, 0, 5), and (30, 5, 10) mm.

### Tool call: run_python_in_slicer

```json
{
  "code": "import slicer.util\n\n# points as list of tuples (x,y,z)\npts = [(0.0, 0.0, 0.0), (10.0, 5.0, 0.0), (20.0, 0.0, 5.0), (30.0, 5.0, 10.0)]\n\nclassName = 'vtkMRMLMarkupsCurveNode'\nnodeName = 'Benchmark Curve'\n\n# Remove any existing node with same name\nfound = [n for n in slicer.util.getNodesByClass(className) if n.GetName() == nodeName]\nfor extra in found[1:]:\n    slicer.mrmlScene.RemoveNode(extra)\n\nnode = slicer.mrmlScene.AddNewNodeByClass(className, nodeName)\nnode.SetName(nodeName)\npts_list = [list(p) for p in pts]\n\n# Set control points\nnode.AddControlPoint(pts_list[0])\nnode.AddControlPoint(pts_list[1])\nnode.AddControlPoint(pts_list[2])\nnode.AddControlPoint(pts_list[3])\n\nprint([(n.GetName(), n.GetClassName()) for n in slicer.util.getNodesByClass(className)])"
}
```

**Result of run_python_in_slicer:**

```json
{"stdout": "[('Benchmark Curve', 'vtkMRMLMarkupsCurveNode')]\n", "stderr": "", "success": true, "error": null, "result": null}
```

## Slicey

The `Benchmark Curve` curve‑markup has been added to the scene with control points at (0, 0, 0), (10, 5, 0), (20, 0, 5) and (30, 5, 10) mm. The only node present is:

```
Benchmark Curve – vtkMRMLMarkupsCurveNode
```
