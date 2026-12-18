# Slicey chat - 2026-12-18 18:56:42

## You

Use Slicer's Sample Data module to download and load the sample data named `MRBrainTumor1`. Name the resulting volume `Brain Tumor`.

### Tool call: run_python_in_slicer

```json
{
  "code": "import SampleData\nvol = SampleData.SampleDataLogic().downloadSample('MRBrainTumor1')\nvol.SetName('Brain Tumor')\nprint(vol.GetName(), vol.GetClassName(), vol.GetID(), vol.GetImageData().GetDimensions())\nprint([n.GetName() for n in slicer.util.getNodesByClass('vtkMRMLVolumeNode')])"
}
```

**Result of run_python_in_slicer:**

```json
{"stdout": "Brain Tumor vtkMRMLScalarVolumeNode vtkMRMLScalarVolumeNode1 (256, 256, 112)\n['Brain Tumor']\n", "stderr": "", "success": true, "error": null, "result": null}
```

## Slicey

Successfully downloaded and loaded the MRBrainTumor1 sample data:

| Property | Value |
|----------|-------|
| Volume Name | Brain Tumor |
| Class | vtkMRMLScalarVolumeNode |
| ID | vtkMRMLScalarVolumeNode1 |
| Dimensions | 256 × 256 × 112 voxels |

The volume is now in the Slicer scene and ready to use.
