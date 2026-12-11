# Slicey chat - 2026-12-11 10:25:19

## You

Create an ROI markup named `Benchmark ROI` centered at RAS coordinate (0, 0, 0) mm, with size (20, 30, 40) mm.

### Tool call: run_python_in_slicer

```json
{
  "code": "import slicer\nroi = slicer.mrmlScene.AddNewNodeByClass('vtkMRMLMarkupsROINode', 'Benchmark ROI')\nroi.SetCenter(0, 0, 0)\nroi.SetSize(20, 30, 40)\nprint([ (roi.GetName(), roi.GetClassName(), roi.GetSize()) ])"
}
```

**Result of run_python_in_slicer:**

```json
{"stdout": "[('Benchmark ROI', 'vtkMRMLMarkupsROINode', (20.0, 30.0, 40.0))]\n", "stderr": "", "success": true, "error": null, "result": null}
```

## Slicey

[('Benchmark ROI', 'vtkMRMLMarkupsROINode', (20.0, 30.0, 40.0))]
