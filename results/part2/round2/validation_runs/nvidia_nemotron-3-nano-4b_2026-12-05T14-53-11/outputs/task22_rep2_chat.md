# Slicey chat - 2026-12-05 15:20:48

## You

Create a curve markup named `Benchmark Curve` passing through these RAS control points in order: (0, 0, 0), (10, 5, 0), (20, 0, 5), and (30, 5, 10) mm.

### Tool call: run_python_in_slicer

```json
{
  "code": "className = 'vtkMRMLMarkupsCurveNode'\nold = [n for n in slicer.util.getNodesByClass(className) if n.GetName() == 'Benchmark Curve']\nif old:\n    node = old[0]\nelse:\n    node = slicer.mrmlScene.AddNewNodeByClass(className, 'Benchmark Curve')\nprint(node.GetID(), node.GetClassName(), node.GetNumberOfControlPoints())\nfor i, pt in enumerate([(0, 0, 0), (10, 5, 0), (20, 0, 5), (30, 5, 10)], start=1):\n    node.AddControlPoint(pt)\nprint(node.GetID(), node.GetClassName(), node.GetNumberOfControlPoints())\nprint([n.GetName() for n in slicer.util.getNodesByClass(className)])"
}
```

**Result of run_python_in_slicer:**

```json
{"stdout": "vtkMRMLMarkupsCurveNode1 vtkMRMLMarkupsCurveNode 0\nvtkMRMLMarkupsCurveNode1 vtkMRMLMarkupsCurveNode 4\n['Benchmark Curve']\n", "stderr": "", "success": true, "error": null, "result": null}
```

## Slicey

vtkMRMLMarkupsCurveNode1 vtkMRMLMarkupsCurveNode 0  
vtkMRMLMarkupsCurveNode1 vtkMRMLMarkupsCurveNode 4  
['Benchmark Curve']
