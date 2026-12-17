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
    "name": "edit_segment_mask_with_numpy",
    "category": "segment",
    "sources": [
      "13",
      "15",
      "esc-0002"
    ],
    "description": "Use when the user wants a segment's voxel mask processed with numpy/scipy, for example growing or shrinking it by a margin in mm, keeping the largest connected component, removing small islands or smoothing, either in place or into a new segment",
    "body": "Read a segment's mask into `lm = slicer.vtkOrientedImageData()` (not `vtk.vtkOrientedImageData`) with the static call `L.GetSegmentBinaryLabelmapRepresentation(segNode, segId, lm)`, where `L = slicer.vtkSlicerSegmentationsModuleLogic` without `()`. It takes three arguments and fills `lm`. This works without any volume; get voxel spacing from `lm.GetSpacing()`. Without a reference volume, `slicer.util.arrayFromSegmentBinaryLabelmap` and `slicer.util.updateSegmentBinaryLabelmapFromArray` fail with 'No reference volume is found', so avoid them here.\n\nUse two scripts. The first loads the file once with `slicer.util.loadSegmentation(path)`, sets the name and prints the segment names. The second (below) fetches the node with `getNode`, edits the mask, writes it back and reads it again. The second script can be rerun safely; never rerun the loader.\n\n- **Grow or shrink by a margin in mm:** don't build structuring elements by hand. Use the Euclidean distance with `sp = lm.GetSpacing()[::-1]`. Shrink: `ndimage.distance_transform_edt(np.pad(mask, 1), sampling=sp)[1:-1, 1:-1, 1:-1] > r`. Grow: `ndimage.distance_transform_edt(~mask, sampling=sp) <= r`.\n- Largest connected component: label the mask with `ndimage.label` and keep the label with the most voxels.\n- Smoothing: blur the mask as float with `ndimage.gaussian_filter` and keep values `>= 0.5`. A size given in mm is the standard deviation; divide it by the spacing in (z, y, x) order.\n- **To keep the original segment**, write into a new one from `s.AddEmptySegment('', newName, color)` and call `s.SeparateSegmentLabelmap(newId)` before writing. Otherwise both segments can share one layer and the write changes the original too. Writing with `out.DeepCopy(lm)` keeps the original grid geometry.\n\nAlways reshape the scalars with `.reshape(lm.GetDimensions()[::-1])`. These do NOT exist: `vtk.vtkOrientedImageData`, `segNode.GetReferenceVolumeNode()`, `displayNode.GetSpacing()`, `slicer.util.getSegmentBinaryLabelmapRepresentation`, `segment.GetData()`, `vtk.vtkConnectedComponentsSegmentation`.\n\n```python\nimport vtk, numpy as np\nfrom vtk.util import numpy_support as ns\nfrom scipy import ndimage\nL = slicer.vtkSlicerSegmentationsModuleLogic\nseg = slicer.util.getNode('MySegmentation')\ns = seg.GetSegmentation()\nsid = s.GetSegmentIdBySegmentName('MySegment')\ndef read(segId):\n    lm = slicer.vtkOrientedImageData()\n    L.GetSegmentBinaryLabelmapRepresentation(seg, segId, lm)\n    return lm, ns.vtk_to_numpy(lm.GetPointData().GetScalars()).reshape(lm.GetDimensions()[::-1]) > 0\nlm, mask = read(sid)\nsp = lm.GetSpacing()[::-1]\nr = 3.0\nresult = ndimage.distance_transform_edt(np.pad(mask, 1), sampling=sp)[1:-1, 1:-1, 1:-1] > r\n# grow: result = ndimage.distance_transform_edt(~mask, sampling=sp) <= r\n# largest component: lab, n = ndimage.label(mask); result = lab == (np.argmax(np.bincount(lab.ravel())[1:]) + 1)\nout = slicer.vtkOrientedImageData()\nout.DeepCopy(lm)\nout.GetPointData().SetScalars(ns.numpy_to_vtk(result.astype(np.uint8).ravel(), deep=True, array_type=vtk.VTK_UNSIGNED_CHAR))\nold = s.GetSegmentIdBySegmentName('MyNewSegment')\nif old:\n    s.RemoveSegment(old)\ntarget = s.AddEmptySegment('', 'MyNewSegment', [0.0, 0.5, 1.0])   # or target = sid to edit in place\ns.SeparateSegmentLabelmap(target)\nL.SetBinaryLabelmapToSegment(out, seg, target, L.MODE_REPLACE)\n_, back = read(target)\n_, orig = read(sid)\nprint(int(mask.sum()), int(orig.sum()), int(result.sum()), int(back.sum()), [s.GetNthSegment(i).GetName() for i in range(s.GetNumberOfSegments())])\n```\n\nBase the reply on the read-back line only. The new count must equal `result.sum()`. When the original should stay unchanged, its read-back count must equal the first number. The segment names must match what the user expects, with no duplicates."
  }
]
