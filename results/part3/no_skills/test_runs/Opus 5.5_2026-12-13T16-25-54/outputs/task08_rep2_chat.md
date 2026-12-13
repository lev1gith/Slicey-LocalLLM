# Slicey chat - 2026-12-13 16:28:14

## You

Use Slicer's Sample Data module to download and load the sample data named `MRHead`. Name the resulting volume `MRHead`.

### Tool call: run_python_in_slicer

```json
{
  "code": "import SampleData\nvol = SampleData.SampleDataLogic().downloadSample('MRHead')\nvol.SetName('MRHead')\nprint(vol.GetID(), vol.GetName(), vol.GetImageData().GetDimensions())"
}
```

**Result of run_python_in_slicer:**

```json
{"stdout": "vtkMRMLScalarVolumeNode1 MRHead (256, 256, 130)\n", "stderr": "", "success": true, "error": null, "result": null}
```

## Slicey

I used the Sample Data module to download `MRHead` and load it into your open Slicer scene. The volume is named `MRHead` (node ID `vtkMRMLScalarVolumeNode1`). Its dimensions are 256 × 256 × 130 voxels.
