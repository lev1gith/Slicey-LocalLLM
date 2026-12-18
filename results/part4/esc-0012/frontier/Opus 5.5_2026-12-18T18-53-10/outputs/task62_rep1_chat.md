# Slicey chat - 2026-12-18 18:53:14

## You

Use Slicer's Sample Data module to download and load the sample data named `MRBrainTumor1`. Name the resulting volume `Brain Tumor`.

### Tool call: run_python_in_slicer

```json
{
  "code": "import SampleData\nvol = SampleData.SampleDataLogic().downloadSample('MRBrainTumor1')\nvol.SetName('Brain Tumor')\n__execResult = {'name': vol.GetName(), 'id': vol.GetID(), 'dims': vol.GetImageData().GetDimensions(), 'spacing': vol.GetSpacing()}"
}
```

**Result of run_python_in_slicer:**

```json
{"stdout": "", "stderr": "", "success": true, "error": null, "result": {"name": "Brain Tumor", "id": "vtkMRMLScalarVolumeNode1", "dims": [256, 256, 112], "spacing": [0.9375000000000001, 0.9375000000000001, 1.4000000000000001]}}
```

## Slicey

I downloaded `MRBrainTumor1` with the Sample Data module, loaded it into your open Slicer scene and renamed the volume to **Brain Tumor**.

- **Node ID:** `vtkMRMLScalarVolumeNode1`
- **Size:** 256 × 256 × 112 voxels
- **Voxel spacing:** 0.9375 × 0.9375 × 1.4 mm
