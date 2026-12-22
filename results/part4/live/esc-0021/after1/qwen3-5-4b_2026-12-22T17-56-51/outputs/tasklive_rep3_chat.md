# Slicey chat - 2026-12-22 18:00:25

## You

Load /Users/leventel/Desktop/personalCode/slicey_proj/slicey_tester/Slicey-LocalLLM/checks/test_files/MRHead.nrrd as `MRHead`, show it in the Green slice view, and move that view to a physical offset of -12 mm.

### Tool call: run_python_in_slicer

```json
{
  "code": "import os\n# Load the volume\nvol = slicer.util.loadVolume('/Users/leventel/Desktop/personalCode/slicey_proj/slicey_tester/Slicey-LocalLLM/checks/test_files/MRHead.nrrd')\nvol.SetName('MRHead')\n\n# Show it in the Green slice view and set offset to -12mm\nlm = slicer.app.layoutManager()\nw = lm.sliceWidget(\"Green\")\nlogic = w.sliceLogic()\ncomp = logic.GetSliceCompositeNode()\ncomp.SetBackgroundVolumeID(vol.GetID())\nsn = w.mrmlSliceNode()\n# Set orientation first\nsn.SetOrientation('Axial')\nlogic.FitSliceToAll()\n# Then set offset (offset is along view normal, Axial is S/I)\nlogic.SetSliceOffset(-12.0)\n\nslicer.app.processEvents()\n\nprint(vol.GetID(), vol.GetName(), vol.GetImageData().GetDimensions())\nprint(comp.GetBackgroundVolumeID(), sn.GetOrientation(), logic.GetSliceOffset())\nprint([(n.GetName(), n.GetID()) for n in slicer.util.getNodesByClass('vtkMRMLScalarVolumeNode')])"
}
```

**Result of run_python_in_slicer:**

```json
{"stdout": "vtkMRMLScalarVolumeNode1 MRHead (256, 256, 130)\nvtkMRMLScalarVolumeNode1 Axial -12.0\n[('MRHead', 'vtkMRMLScalarVolumeNode1')]\n", "stderr": "", "success": true, "error": null, "result": null}
```

## Slicey

Done. The volume `MRHead` has been successfully:

- Loaded from the NRRD file with dimensions (256×256×130) voxels
- Displayed as background in the Green slice view with Axial orientation
- Positioned at a physical offset of -12 mm along the S/I axis (normal to axial view)
