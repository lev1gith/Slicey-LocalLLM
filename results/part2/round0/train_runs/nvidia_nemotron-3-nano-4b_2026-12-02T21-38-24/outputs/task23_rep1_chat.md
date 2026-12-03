# Slicey chat - 2026-12-02 22:07:47

## You

Create an ROI markup named `Benchmark ROI` centered at RAS coordinate (0, 0, 0) mm, with size (20, 30, 40) mm.

### Tool call: run_python_in_slicer

```json
{
  "code": "import slicer\nroi = slicer.mrmlScene.AddNewNodeByClass('vtkMRMLMarkupsROINode', 'Benchmark ROI')\nroi.SetCenter(0, 0, 0)\nroi.SetSize(20, 30, 40)\nprint(roi.GetID(), roi.GetName(), list(roi.GetSize()))"
}
```

**Result of run_python_in_slicer:**

```json
{"stdout": "vtkMRMLMarkupsROINode1 Benchmark ROI [20.0, 30.0, 40.0]\n", "stderr": "", "success": true, "error": null, "result": null}
```

## Slicey

Benchmark ROI vtkMRMLMarkupsROINode [20.0, 30.0, 40.0]
