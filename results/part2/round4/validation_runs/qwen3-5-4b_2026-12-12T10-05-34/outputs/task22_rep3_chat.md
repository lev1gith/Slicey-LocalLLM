# Slicey chat - 2026-12-12 10:38:18

## You

Create a curve markup named `Benchmark Curve` passing through these RAS control points in order: (0, 0, 0), (10, 5, 0), (20, 0, 5), and (30, 5, 10) mm.

### Tool call: run_python_in_slicer

```json
{
  "code": "def getOrCreate(cls, name):\n    found = [n for n in slicer.util.getNodesByClass(cls) if n.GetName() == name]\n    for extra in found[1:]:\n        slicer.mrmlScene.RemoveNode(extra)\n    return found[0] if found else slicer.mrmlScene.AddNewNodeByClass(cls, name)\n\ncurve = getOrCreate(\"vtkMRMLMarkupsCurveNode\", \"Benchmark Curve\")\ncurve.RemoveAllControlPoints()\ncurve.AddControlPoint([0.0, 0.0, 0.0])\ncurve.AddControlPoint([10.0, 5.0, 0.0])\ncurve.AddControlPoint([20.0, 0.0, 5.0])\ncurve.AddControlPoint([30.0, 5.0, 10.0])\n\np = [0]*3\ncurve.GetNthControlPointPositionWorld(2, p)\n\nprint(curve.GetName(), curve.GetNumberOfControlPoints(), p, curve.GetCurveLengthWorld())\nprint([(n.GetName(), n.GetClassName()) for n in slicer.util.getNodesByClass(\"vtkMRMLMarkupsNode\")])"
}
```

**Result of run_python_in_slicer:**

```json
{"stdout": "Benchmark Curve 4 [20.0, 0.0, 5.0] 36.3207013232414\n[('Benchmark Curve', 'vtkMRMLMarkupsCurveNode')]\n", "stderr": "", "success": true, "error": null, "result": null}
```

## Slicey

Successfully created the `Benchmark Curve` markup with:
- **Class**: `vtkMRMLMarkupsCurveNode`
- **Control Points** (RAS coordinates in mm): 
  - Point 0: (0, 0, 0)
  - Point 1: (10, 5, 0)
  - Point 2: (20, 0, 5)
  - Point 3: (30, 5, 10)
- **Curve length**: ~36.32 mm

The curve is now available in the Slicer scene and can be used for tracing or measurement tasks.
