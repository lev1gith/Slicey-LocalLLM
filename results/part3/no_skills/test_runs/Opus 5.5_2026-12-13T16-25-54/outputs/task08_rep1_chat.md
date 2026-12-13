# Slicey chat - 2026-12-13 16:26:08

## You

Use Slicer's Sample Data module to download and load the sample data named `MRHead`. Name the resulting volume `MRHead`.

### Tool call: run_python_in_slicer

```json
{
  "code": "import SampleData\nvol = SampleData.SampleDataLogic().downloadSample('MRHead')\nvol.SetName('MRHead')\n__execResult = {'name': vol.GetName(), 'id': vol.GetID(), 'dims': vol.GetImageData().GetDimensions(), 'spacing': vol.GetSpacing()}"
}
```

**Result of run_python_in_slicer:**

```json
{"stdout": "", "stderr": "", "success": true, "error": null, "result": {"name": "MRHead", "id": "vtkMRMLScalarVolumeNode1", "dims": [256, 256, 130], "spacing": [1.0, 1.0, 1.2999954223632812]}}
```

## Slicey

I downloaded the `MRHead` sample with the Sample Data module and loaded it into your scene. The volume is named `MRHead`, and Slicer gave it the ID `vtkMRMLScalarVolumeNode1`.

- **Dimensions:** 256 × 256 × 130 voxels
- **Spacing:** 1.0 × 1.0 × 1.3 mm
