# Slicey chat - 2026-12-18 18:56:11

## You

Use Slicer's Sample Data module to download and load the sample data named `MRBrainTumor1`. Name the resulting volume `Brain Tumor`.

### Tool call: run_python_in_slicer

```json
{
  "code": "import SampleData\nvol = SampleData.SampleDataLogic().downloadSample('MRBrainTumor1')\nvol.SetName('Brain Tumor')\nprint(vol.GetName(), vol.GetClassName(), vol.GetID(), vol.GetImageData().GetDimensions())\nnodes = slicer.util.getNodesByClass('vtkMRMLVolumeNode')\nprint([n.GetName() for n in nodes])"
}
```

**Result of run_python_in_slicer:**

```json
{"stdout": "Brain Tumor vtkMRMLScalarVolumeNode vtkMRMLScalarVolumeNode1 (256, 256, 112)\n['Brain Tumor']\n", "stderr": "", "success": true, "error": null, "result": null}
```

## Slicey

Done! The MRBrainTumor1 sample data has been downloaded and loaded as volume **"Brain Tumor"** in your scene. 

The volume details:
- **Name**: Brain Tumor
- **Class**: vtkMRMLScalarVolumeNode
- **Dimensions**: 256 × 256 × 112 voxels
