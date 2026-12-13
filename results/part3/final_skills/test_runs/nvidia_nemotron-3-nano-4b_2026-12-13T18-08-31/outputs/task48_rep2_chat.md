# Slicey chat - 2026-12-13 19:18:05

## You

Load `/Users/leventel/Desktop/personalCode/slicey_proj/slicey_tester/Slicey-LocalLLM/checks/test_files/islands.seg.nrrd` as `Island Segmentation`. Export its `TumorMask` segment to a label map volume and save that label map at `/Users/leventel/Desktop/personalCode/slicey_proj/slicey_tester/Slicey-LocalLLM/checks/test_files/outputs/tumor_label.nrrd`.

### Tool call: run_python_in_slicer

```json
{
  "code": "import os, vtk\nfrom DICOMLib import DICOMUtils  # not needed maybe\n\n# Load segmentation file once\nsegPath = '/Users/leventel/Desktop/personalCode/slicey_proj/slicey_tester/Slicey-LocalLLM/checks/test_files/islands.seg.nrrd'\nsegNode = slicer.util.loadSegmentation(segPath)\nprint('Loaded seg node:', segNode.GetName(), segNode.GetClassName())\n\n# Get segmentation\ns = segNode.GetSegmentation()\nsegment_id = s.GetSegmentIdBySegmentName('TumorMask')\nif segment_id == '':\n    print('Segment TumorMask not found')\nelse:\n    seg = s.GetSegment(segment_id)\n    print('Found segment:', seg.GetName(), seg.GetNumberOfControlPoints())\n\n# Create a label map volume from this segment\nimport vtk, numpy as np\nfrom vtk.util import numpy_support as ns\n\nvol = slicer.mrmlScene.AddNewNodeByClass('vtkMRMLLabelMapVolumeNode', 'TumorLabelMap')\nvol.SetName('TumorLabelMap')\n\n# Get the segmentation binary labelmap representation\nlm = slicer.vtkSlicerSegmentationsModuleLogic()\nL.GetSegmentBinaryLabelmapRepresentation(segNode, segment_id, lm)\nmask = ns.vtk_to_numpy(lm.GetPointData().GetScalars()).astype(np.uint8).reshape(lm.GetDimensions()[::-1])\n\n# Update label map volume with mask\nseg.SetReferenceImageGeometryParameterFromVolumeNode(vol)  # need to set reference? Actually label map is separate.\n# According to earlier: updateSegmentBinaryLabelmapFromArray writes directly.\n\nfrom vtk import VTK_UNSIGNED_CHAR\nmask_vtk = ns.numpy_to_vtk(mask.ravel(), deep=True, array_type=VTK_UNSIGNED_CHAR)\nseg.SetBinaryLabelmapToVolume(vol.GetID(), mask_vtk)  # but seg is a segmentation, not volume?\n\n# Actually we need to update the label map volume directly: slicer.util.updateSegmentBinaryLabelmapFromArray\nslicer.util.updateSegmentBinaryLabelmapFromArray(mask, vol, segment_id, segNode)\n\nprint('Created label map node:', vol.GetName())\n\n# Save label map volume as .nrrd\noutPath = '/Users/leventel/Desktop/personalCode/slicey_proj/slicey_tester/Slicey-LocalLLM/checks/test_files/outputs/tumor_label.nrrd'\nok = slicer.util.saveNode(vol, outPath)\nprint('Save ok:', ok, 'file exists', os.path.exists(outPath), 'size', os.path.getsize(outPath) if os.path.exists(outPath) else 0)\n\n# Verify only one label map node with that name\nnodes = [n for n in slicer.util.getNodesByClass('vtkMRMLLabelMapVolumeNode')]\nprint([(n.GetName(), n.GetID()) for n in nodes])"
}
```

**Result of run_python_in_slicer:**

```json
{"stdout": "Loaded seg node: islands vtkMRMLSegmentationNode\n", "stderr": "", "success": false, "error": "Traceback (most recent call last):\n  File \"/Applications/3D Slicer 5.13.0 2026-10-30.app/Contents/Extensions-35439/Sandbox/lib/Slicer-5.13/qt-scripted-modules/SliceyLib/PythonExecutor.py\", line 117, in executeInProcess\n    exec(code, execGlobals)\n  File \"<string>\", line 16, in <module>\nAttributeError: 'vtkSegmentationCorePython.vtkSegment' object has no attribute 'GetNumberOfControlPoints'\n", "result": null}
```
