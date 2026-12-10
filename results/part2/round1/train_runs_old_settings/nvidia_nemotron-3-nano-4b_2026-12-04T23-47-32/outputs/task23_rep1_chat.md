# Slicey chat - 2026-12-05 00:13:58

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

The ROI markup **Benchmark ROI** has been created at RAS (0, 0, 0) mm with size (20, 30, 40) mm.  

```python
roi = slicer.mrmlScene.AddNewNodeByClass('vtkMRMLMarkupsROINode', 'Benchmark ROI')
roi.SetCenter(0, 0, 0)
roi.SetSize(20, 30, 40)
print(roi.GetName(), roi.GetClassName(), list(roi.GetSize()))
```
