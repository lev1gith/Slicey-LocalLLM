
### Tool call: run_python_in_slicer

```json
{
  "code": "import SampleData\nvol = SampleData.SampleDataLogic().downloadSample('mrhead')\nvol.SetName('MyMRHead')\nprint(vol.GetName(), vol.GetClassName(), vol.GetID(), vol.GetImageData().GetDimensions())\nnodes = slicer.util.getNodesByClass('vtkMRMLScalarVolumeNode')\nprint([(n.GetName(), n.GetID()) for n in nodes])"
}
```

**Result of run_python_in_slicer:**

```json
{"stdout": "", "stderr": "", "success": false, "error": "Traceback (most recent call last):\n  File \"/Applications/3D Slicer 5.13.0 2026-10-30.app/Contents/Extensions-35439/Sandbox/lib/Slicer-5.13/qt-scripted-modules/SliceyLib/PythonExecutor.py\", line 117, in executeInProcess\n    exec(code, execGlobals)\n  File \"<string>\", line 2, in <module>\n  File \"/Applications/3D Slicer 5.13.0 2026-10-30.app/Contents/lib/Slicer-5.13/qt-scripted-modules/SampleData.py\", line 1045, in downloadSample\n    return self.downloadSamples(sampleName)[0]\n           ~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~^^^\nIndexError: list index out of range\n", "result": null}
```

### Tool call: run_python_in_slicer

```json
{
  "code": "for cat, srcs in slicer.modules.sampleDataSources.items():\n    print(cat, [s.sampleName for s in srcs])"
}
```

**Result of run_python_in_slicer:**

```json
{"stdout": "Sandbox ['CTLiverSegmentation']\nGeneral ['MRHead', 'CTChest', 'CTACardio', 'DTIBrain', 'MRBrainTumor1', 'MRBrainTumor2', 'BaselineVolume', 'DTIVolume', 'DWIVolume', 'CTAAbdomenPanoramix', 'CBCTDentalSurgery', 'MRUSProstate', 'CTMRBrain', 'CBCTMRHead', 'CTLiver', 'CTPCardioSeq', 'CTCardioSeq']\nDevelopment ['TinyPatient']\n", "stderr": "", "success": true, "error": null, "result": null}
```

### Tool call: run_python_in_slicer

```json
{
  "code": "import SampleData\nvol = SampleData.SampleDataLogic().downloadSample('MRHead')\nvol.SetName('MyMRHead')\nprint(vol.GetName(), vol.GetClassName(), vol.GetID(), vol.GetImageData().GetDimensions())\nnodes = slicer.util.getNodesByClass('vtkMRMLScalarVolumeNode')\nprint([(n.GetName(), n.GetID()) for n in nodes])"
}
```

**Result of run_python_in_slicer:**

```json
{"stdout": "MyMRHead vtkMRMLScalarVolumeNode vtkMRMLScalarVolumeNode1 (256, 256, 130)\n[('MyMRHead', 'vtkMRMLScalarVolumeNode1')]\n", "stderr": "", "success": true, "error": null, "result": null}
```

### Tool call: run_python_in_slicer

```json
{
  "code": "found = [n for n in slicer.util.getNodesByClass('vtkMRMLScalarVolumeNode') if n.GetName() == 'MyMRHead']\nvol = found[0]\nvrLogic = slicer.modules.volumerendering.logic()\ndn = vrLogic.CreateDefaultVolumeRenderingNodes(vol)\ndn.SetVisibility(True)\nv = slicer.app.layoutManager().threeDWidget(0).threeDView()\nv.resetFocalPoint()\nv.resetCamera()\nprint(vol.GetName(), dn.GetClassName(), dn.GetVisibility())"
}
```

**Result of run_python_in_slicer:**

```json
{"stdout": "MyMRHead vtkMRMLGPURayCastVolumeRenderingDisplayNode 1\n", "stderr": "", "success": true, "error": null, "result": null}
```

## Slicey

Done! The **MRHead** sample data has been downloaded and displayed in the 3D view:

- **Volume name**: MyMRHead
- **Class**: vtkMRMLScalarVolumeNode
- **Dimensions**: 256 × 256 × 130 voxels
- **Volume rendering display node**: Created and enabled (vtkMRMLGPURayCastVolumeRenderingDisplayNode)

The head CT is now shown in the 3D view with volume rendering.
