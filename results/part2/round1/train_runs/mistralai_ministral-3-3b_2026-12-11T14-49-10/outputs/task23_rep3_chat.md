# Slicey chat - 2026-12-11 15:53:55

## You

Create an ROI markup named `Benchmark ROI` centered at RAS coordinate (0, 0, 0) mm, with size (20, 30, 40) mm.

### Tool call: run_python_in_slicer

```json
{
  "code": "roi = slicer.mrmlScene.AddNewNodeByClass(\"vtkMRMLMarkupsROINode\", \"Benchmark ROI\")\nroi.SetCenter(0, 0, 0)\nroi.SetSize(20, 30, 40)\nprint(roi.GetID(), roi.GetName(), roi.GetNumberOfControlPoints(), [roi.GetSize()])"
}
```

**Result of run_python_in_slicer:**

```json
{"stdout": "vtkMRMLMarkupsROINode1 Benchmark ROI 1 [(20.0, 30.0, 40.0)]\n", "stderr": "", "success": true, "error": null, "result": null}
```

## Slicey

The `Benchmark ROI` markup has been created successfully with the following details:

- **Name:** Benchmark ROI
- **Center (RAS coordinates):** (0, 0, 0) mm
- **Size:** (20, 30, 40) mm

You can verify it in Slicer's Markups module. Would you like to add this markup to the scene immediately?
