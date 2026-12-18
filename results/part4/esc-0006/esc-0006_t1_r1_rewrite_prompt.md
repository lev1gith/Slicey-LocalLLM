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



## Skills to rewrite

[
  {
    "name": "crop_volume_with_roi",
    "category": "volume_processing",
    "sources": [
      "esc-0004",
      "esc-0006"
    ],
    "description": "Use when the user wants a volume cropped to an ROI box, or resampled to a new voxel spacing (whole volume or ROI), as a new volume while the original stays unchanged",
    "body": "Cropping and resampling use a Crop Volume parameters node and the module logic. Create a `vtkMRMLCropVolumeParametersNode`, set the input volume ID and the ROI ID, then call `slicer.modules.cropvolume.logic().Apply(params)`. Apply creates a **new** output volume and does not modify the input. Get it with `slicer.mrmlScene.GetNodeByID(params.GetOutputVolumeNodeID())` and give it the name the user asked for.\n\n- Plain crop: `params.SetVoxelBased(True)` keeps the original voxels and spacing.\n- Resample: `params.SetVoxelBased(False)`. `params.SetSpacingScalingConst(f)` takes **one float**, a scale factor, not a spacing and not a list. Output spacing = input spacing x `f`. With `params.SetIsotropicResampling(True)` all axes get the smallest input spacing x `f`. So for a target spacing `t` in mm: `f = t / min(vol.GetSpacing())`.\n- Resample the whole volume (same region): make the ROI from the volume's bounds. `GetRASBounds(b)` fills `[xmin, xmax, ymin, ymax, zmin, zmax]`, so center is `((b[0]+b[1])/2, (b[2]+b[3])/2, (b[4]+b[5])/2)` and size is `(b[1]-b[0], b[3]-b[2], b[5]-b[4])`.\n- Call `slicer.modules.cropvolume.logic()` directly. These do NOT exist or do not work: `slicer.modules.cropvol`, `import slicer.modules.cropvolume`, `logic.CropVolumeByROI`, `SlicerCore`, `params.UpdateReferences()`, `params.GetOutputVolumeNode()` before Apply, `SetSpacingScalingConst([..])`, `vtk.vtkInterpolateLinear`.\n- Put all steps in one script; variables are lost between calls. If a script fails after loading, get nodes with `slicer.util.getNode(name)` instead of loading again.\n\n```python\nimport numpy as np\nvol = slicer.util.loadVolume(path)\nvol.SetName('MyVolume')\norig = slicer.util.arrayFromVolume(vol).copy()\nb = [0]*6\nvol.GetRASBounds(b)\nroi = slicer.mrmlScene.AddNewNodeByClass('vtkMRMLMarkupsROINode', 'MyROI')\nroi.SetCenter((b[0]+b[1])/2, (b[2]+b[3])/2, (b[4]+b[5])/2)\nroi.SetSize(b[1]-b[0], b[3]-b[2], b[5]-b[4])   # or the box the user gave\nparams = slicer.mrmlScene.AddNewNodeByClass('vtkMRMLCropVolumeParametersNode')\nparams.SetInputVolumeNodeID(vol.GetID())\nparams.SetROINodeID(roi.GetID())\nparams.SetVoxelBased(False)          # True for a plain crop\nparams.SetIsotropicResampling(True)\nparams.SetSpacingScalingConst(3.0 / min(vol.GetSpacing()))   # target 3 mm\nslicer.modules.cropvolume.logic().Apply(params)\nout = slicer.mrmlScene.GetNodeByID(params.GetOutputVolumeNodeID())\nout.SetName('MyResampledVolume')\nslicer.mrmlScene.RemoveNode(roi)   # if the user did not ask for the box\nb2 = [0]*6\nout.GetRASBounds(b2)\nprint(out.GetImageData().GetDimensions(), out.GetSpacing(), b, b2)\nprint(np.array_equal(orig, slicer.util.arrayFromVolume(vol)), vol.GetSpacing(), out.GetID() != vol.GetID())\nprint([n.GetName() for n in slicer.util.getNodesByClass('vtkMRMLScalarVolumeNode')])\n```\n\nBefore replying, confirm: the output is a separate node with the requested name, its spacing is the requested one, its bounds match the ROI (for a whole-volume resample, the original's bounds), the original array and spacing are unchanged, and each volume name appears once. A plain crop keeps whole voxels, so it can be about one voxel smaller than the box per axis; that is expected."
  }
]
