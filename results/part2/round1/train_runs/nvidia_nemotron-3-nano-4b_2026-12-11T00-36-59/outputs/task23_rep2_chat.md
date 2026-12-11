# Slicey chat - 2026-12-11 01:55:58

## You

Create an ROI markup named `Benchmark ROI` centered at RAS coordinate (0, 0, 0) mm, with size (20, 30, 40) mm.

### Tool call: run_python_in_slicer

```json
{
  "code": "roi = slicer.mrmlScene.AddNewNodeByClass('vtkMRMLMarkupsROINode', 'Benchmark ROI')\nroi.SetCenter(0, 0, 0)\nroi.SetSize(20, 30, 40)\nprint(roi.GetID(), roi.GetName(), list(roi.GetSize()))"
}
```

**Result of run_python_in_slicer:**

```json
{"stdout": "vtkMRMLMarkupsROINode1 Benchmark ROI [20.0, 30.0, 40.0]\n", "stderr": "", "success": true, "error": null, "result": null}
```

## Slicey

The ROI markup `Benchmark ROI` has been created:

- **Node name:** Benchmark ROI  
- **Node ID:** vtkMRMLMarkupsROINode1  
- **Center (RAS mm):** [0, 0, 0]  
- **Size (full edge lengths mm):** [20.0, 30.0, 40.0]
