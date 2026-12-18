You are reviewing skills for small language models (3–4B parameters) that operate 3D Slicer through an assistant called Slicey. The models run Python inside Slicer with `run_python_in_slicer`, and they read these skills in their system prompt before every request.

The skills below were drafted from a few specific example requests. Your job is to rewrite each one so it teaches the **general technique** and works for any similar request, including ones nobody has seen yet. You don't get the example requests, on purpose: a skill must make sense without them.

## Rewrite each skill so that

- **It describes the technique, not a request.** "Load a volume file and give the node a specific name", not "load the head scan and call it …".
- **It has no specifics from the examples:**
  - no file or folder names and no paths (use `path`, `folder`);
  - no node, segment or series names from a request (use `"MyVolume"`, `"MySegment"`, `"MySeries"`);
  - no specific numbers such as thresholds, sizes, coordinates or colors. **Keep the example values in the draft's code as they are:** the drafts already use placeholder values. Never replace them with typical real-world values (e.g. common CT thresholds), and only change a value that is listed as a problem below;
  - no task numbers.
- **It doesn't mention tests, the benchmark, checks or "the task".** The models are helping a user with a real request. Write "the user usually expects exactly one node", not "the check expects exactly one node".
- **Its wording is your own,** in short plain sentences. Don't keep phrases that read like they were copied from a request.
- **The useful content stays:** the exact Slicer API names, the code example, the "these functions do NOT exist" lists and the checks to run before replying. Don't invent new API calls. If a call in the draft looks wrong to you, remove it rather than guessing a replacement.
- **It stays short:** a few sentences and one code example. Cut repetition.

If a skill can't be made general, because it only makes sense for one specific request, leave it out of your reply.

## Output format

Reply with **only** a JSON list, with no text before or after it and no code fences. Keep each skill's `name`, `category` and `sources` exactly as they are, and rewrite `description` (one line, saying when the skill applies) and `body` (Markdown).

## Problems the previous version had

These skills were rejected before for the problems below, and the drafts were changed to fix them. Make sure your rewrite doesn't bring any of them back.

### crop_volume_with_roi
- uses number from task 20, 22, 23: 30
- uses number from task 20, 23: 40
- uses number from task 20: 50

## Skills to rewrite

[
  {
    "name": "crop_volume_with_roi",
    "category": "volume_processing",
    "sources": [
      "esc-0004"
    ],
    "description": "Use when the user wants a volume cropped (or cropped and resampled) to an ROI box into a new volume, keeping the original unchanged",
    "body": "Crop Volume uses a parameters node and the module logic. Create a `vtkMRMLCropVolumeParametersNode`, set the input volume ID and the ROI ID, then call `slicer.modules.cropvolume.logic().Apply(params)`. Apply makes a **new** output volume and leaves the input unchanged. Get it with `slicer.mrmlScene.GetNodeByID(params.GetOutputVolumeNodeID())` and rename it.\n\n- `params.SetVoxelBased(True)` is a plain crop with the same voxels and spacing. `SetVoxelBased(False)` resamples; then `params.SetSpacingScalingConst(s)` scales the spacing and `params.SetIsotropicResampling(True)` makes it equal on all axes.\n- Call `slicer.modules.cropvolume.logic()` directly, with no import.\n- These do NOT exist or do not crop: `slicer.modules.cropvol`, `import slicer.modules.cropvolume`, `logic.CropVolumeByROI`, `SlicerCore`, `params.UpdateReferences()`, `params.GetOutputVolumeNode()` before Apply, `vtk.vtkInterpolateLinear`.\n- Do everything in one script; variables are lost between calls. If a script fails after loading, fetch nodes with `slicer.util.getNode(name)` instead of loading again.\n\n```python\nimport numpy as np\nvol = slicer.util.loadVolume(path)\nvol.SetName('MyVolume')\norig = slicer.util.arrayFromVolume(vol).copy()\nroi = slicer.mrmlScene.AddNewNodeByClass('vtkMRMLMarkupsROINode', 'MyROI')\nroi.SetCenter(1, 2, 3)\nroi.SetSize(12, 16, 24)\nparams = slicer.mrmlScene.AddNewNodeByClass('vtkMRMLCropVolumeParametersNode')\nparams.SetInputVolumeNodeID(vol.GetID())\nparams.SetROINodeID(roi.GetID())\nparams.SetVoxelBased(True)\nslicer.modules.cropvolume.logic().Apply(params)\nout = slicer.mrmlScene.GetNodeByID(params.GetOutputVolumeNodeID())\nout.SetName('MyCroppedVolume')\nb = [0]*6\nout.GetRASBounds(b)\nprint(out.GetImageData().GetDimensions(), out.GetSpacing(), b)\nprint(np.array_equal(orig, slicer.util.arrayFromVolume(vol)), out.GetID() != vol.GetID())\nprint([n.GetName() for n in slicer.util.getNodesByClass('vtkMRMLScalarVolumeNode')])\n```\n\nBefore replying, confirm: the output is a separate node with the requested name, its bounds lie inside the ROI, the original array is unchanged, and each volume name appears once. A plain crop keeps whole voxels only, so the output may be about one voxel smaller than the box per axis; that is expected."
  }
]
