# Slicey chat - 2026-11-29 12:35:26

## You

Use Slicer's Sample Data module to download and load the sample data named `MRHead`. Name the resulting volume `MRHead`.

### Tool call: run_python_in_slicer

```json
{
  "code": "import SampleData\nv = SampleData.SampleDataLogic().downloadSample('MRHead')\nv.SetName('MRHead')\n__execResult = {'name': v.GetName(), 'id': v.GetID(), 'dims': v.GetImageData().GetDimensions(), 'spacing': v.GetSpacing()}"
}
```

**Result of run_python_in_slicer:**

```json
{"stdout": "", "stderr": "", "success": true, "error": null, "result": {"name": "MRHead", "id": "vtkMRMLScalarVolumeNode1", "dims": [256, 256, 130], "spacing": [1.0, 1.0, 1.2999954223632812]}}
```

## Slicey

I downloaded the `MRHead` sample through the Sample Data module and loaded it into your open Slicer scene. The volume is named `MRHead` (node ID `vtkMRMLScalarVolumeNode1`). It's 256 × 256 × 130 voxels, with a spacing of 1.0 × 1.0 × 1.3 mm.
