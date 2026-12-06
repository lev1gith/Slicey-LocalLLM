# Slicey chat - 2026-12-05 15:02:07

## You

Create a curve markup named `Benchmark Curve` passing through these RAS control points in order: (0, 0, 0), (10, 5, 0), (20, 0, 5), and (30, 5, 10) mm.

### Tool call: run_python_in_slicer

```json
{
  "code": "# Create curve markup named 'Benchmark Curve' with RAS control points\nexisting = [n for n in slicer.util.getNodesByClass('vtkMRMLMarkupsCurveNode') if n.GetName() == 'Benchmark Curve']\nif existing:\n    # Node exists, just add control points to it\n    line = existing[0]\nelse:\n    # Create new node\n    line = slicer.mrmlScene.AddNewNodeByClass('vtkMRMLMarkupsCurveNode', 'Benchmark Curve')\n\n# Add control points in order: (0,0,0), (10,5,0), (20,0,5), (30,5,10)\npoints = [[0.0, 0.0, 0.0], [10.0, 5.0, 0.0], [20.0, 0.0, 5.0], [30.0, 5.0, 10.0]]\nline.AddControlPoint(points[0])\nline.AddControlPoint(points[1])\nline.AddControlPoint(points[2])\nline.AddControlPoint(points[3])\n\n# Print result\nprint('Name:', line.GetName())\nprint('Class:', line.GetClassName())\nprint('Number of control points:', line.GetNumberOfControlPoints())\nfor i in range(line.GetNumberOfControlPoints()):\n    pos = [0]*3\n    line.GetNthControlPointPositionWorld(i, pos)\n    print(f'CP {i}:', pos)\n\n# Check unique names\nnode_names = [n.GetName() for n in slicer.util.getNodesByClass('vtkMRMLMarkupsCurveNode')]\nprint(node_names)"
}
```

**Result of run_python_in_slicer:**

```json
{"stdout": "Name: Benchmark Curve\nClass: vtkMRMLMarkupsCurveNode\nNumber of control points: 4\nCP 0: [0, 0, 0]\nCP 1: [10.0, 5.0, 0.0]\nCP 2: [20.0, 0.0, 5.0]\nCP 3: [30.0, 5.0, 10.0]\n['Benchmark Curve']\n", "stderr": "", "success": true, "error": null, "result": null}
```
