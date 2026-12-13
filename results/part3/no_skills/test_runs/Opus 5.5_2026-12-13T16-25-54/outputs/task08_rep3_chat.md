# Slicey chat - 2026-12-13 16:30:21

## You

Use Slicer's Sample Data module to download and load the sample data named `MRHead`. Name the resulting volume `MRHead`.

### Tool call: run_python_in_slicer

```json
{
  "code": "import SampleData\nvol = SampleData.SampleDataLogic().downloadSample('MRHead')\nvol.SetName('MRHead')\nprint(vol.GetID(), vol.GetName(), vol.GetImageData().GetDimensions(), vol.GetSpacing())"
}
```

**Result of run_python_in_slicer:**

```json
{"stdout": "vtkMRMLScalarVolumeNode1 MRHead (256, 256, 130) (1.0, 1.0, 1.2999954223632812)\n", "stderr": "", "success": true, "error": null, "result": null}
```

## Slicey

I downloaded the `MRHead` sample through Sample Data, loaded it into your current scene and named the volume `MRHead`.

- **Node ID:** `vtkMRMLScalarVolumeNode1`
- **Dimensions:** 256 × 256 × 130 voxels
- **Spacing:** 1.0 × 1.0 × 1.3 mm
