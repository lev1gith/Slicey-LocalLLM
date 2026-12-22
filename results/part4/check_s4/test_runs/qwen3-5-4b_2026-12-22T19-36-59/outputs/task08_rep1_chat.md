# Slicey chat - 2026-12-22 19:38:32

## You

Use Slicer's Sample Data module to download and load the sample data named `MRHead`. Name the resulting volume `MRHead`.

### Tool call: run_python_in_slicer

```json
{
  "code": "import SampleData\nvol = SampleData.SampleDataLogic().downloadSample('MRHead')\nvol.SetName('MRHead')\nprint(vol.GetName(), vol.GetClassName(), vol.GetID())\ndims = vol.GetImageData().GetDimensions()\nprint(dims)\nprint([(n.GetName(), n.GetClassName()) for n in slicer.util.getNodesByClass('vtkMRMLScalarVolumeNode')])"
}
```

**Result of run_python_in_slicer:**

```json
{"stdout": "MRHead vtkMRMLScalarVolumeNode vtkMRMLScalarVolumeNode1\n(256, 256, 130)\n[('MRHead', 'vtkMRMLScalarVolumeNode')]\n", "stderr": "", "success": true, "error": null, "result": null}
```

## Slicey

Done. The MRHead sample data has been downloaded and loaded into the scene:

- **Volume name:** MRHead  
- **Class:** vtkMRMLScalarVolumeNode  
- **ID:** vtkMRMLScalarVolumeNode1  
- **Dimensions:** (256, 256, 130) pixels
