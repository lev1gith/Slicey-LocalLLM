# Slicey chat - 2026-12-02 23:02:57

## You

Create an ROI markup named `Benchmark ROI` centered at RAS coordinate (0, 0, 0) mm, with size (20, 30, 40) mm.

### Tool call: run_python_in_slicer

```json
{
  "code": "roi = slicer.mrmlScene.AddNewNodeByClass(\"vtkMRMLMarkupsROINode\", \"Benchmark ROI\")\nroi.SetCenter(0, 0, 0)\nroi.SetSize(20, 30, 40)\nprint(roi.GetID(), roi.GetName(), roi.GetClassName(), [c for c in roi.GetSize()], list(roi.GetCenter()))\n\n# Check that only one ROI node with this name exists\nnodes = slicer.util.getNodesByClass(\"vtkMRMLMarkupsROINode\")\nprint([n.GetName() for n in nodes])\n"
}
```

**Result of run_python_in_slicer:**

```json
{"stdout": "vtkMRMLMarkupsROINode1 Benchmark ROI vtkMRMLMarkupsROINode [20.0, 30.0, 40.0] [0.0, 0.0, 0.0]\n['Benchmark ROI']\n", "stderr": "", "success": true, "error": null, "result": null}
```

## Slicey

Benchmark ROI vtkMRMLMarkupsROINode [20.0, 30.0, 40.0]
