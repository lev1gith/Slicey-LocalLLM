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
    "description": "Use when a segment's voxel mask must be processed with numpy/scipy (grow or shrink by a margin in mm, keep the largest connected component, remove small islands, smooth), either in place or into a new segment",
    "body": "Do everything in **one script that is safe to rerun**. It finds the segmentation by name, loads the file only if it is missing, sets the name, edits the mask, writes it and reads it back. Copy the example exactly, including the import lines, because `np` is needed. Change only the path, names, radius and the `result =` line.\n\nRead a mask with the static call `L.GetSegmentBinaryLabelmapRepresentation(seg, segId, lm)`, where `L = slicer.vtkSlicerSegmentationsModuleLogic` without `()` and `lm = slicer.vtkOrientedImageData()`. It works without a volume. Don't use `slicer.util.arrayFromSegmentBinaryLabelmap` or `updateSegmentBinaryLabelmapFromArray` here: they fail with 'No reference volume is found'. `out.DeepCopy(lm)` keeps the segment's grid geometry.\n\n- **Shrink by r mm:** `ndimage.distance_transform_edt(np.pad(mask, 1), sampling=sp)[1:-1, 1:-1, 1:-1] > r`. **Grow:** `ndimage.distance_transform_edt(~mask, sampling=sp) <= r`. Don't build structuring elements by hand.\n- **Largest component:** `lab, n = ndimage.label(mask)`, then `result = lab == (np.argmax(np.bincount(lab.ravel())[1:]) + 1)`.\n- **Smooth:** `ndimage.gaussian_filter(mask.astype(float), [mm / x for x in sp]) >= 0.5`.\n\n\"Save as a separate or new segment\" means a new segment in the same node, not a file. When the original must stay unchanged, **never** pass the original `sid` to `SetBinaryLabelmapToSegment`. Edit in place (`target = sid`) only if the user asks for that. Don't build closed surfaces, export STL or call `saveNode` unless the user asks for a file. Don't write a second checking script: the last print is the check.\n\n```python\nimport vtk, numpy as np\nfrom vtk.util import numpy_support as ns\nfrom scipy import ndimage\nL = slicer.vtkSlicerSegmentationsModuleLogic\nfound = [n for n in slicer.util.getNodesByClass('vtkMRMLSegmentationNode') if n.GetName() == 'MySegmentation']\nseg = found[0] if found else slicer.util.loadSegmentation(path)\nseg.SetName('MySegmentation')\ns = seg.GetSegmentation()\nsid = s.GetSegmentIdBySegmentName('MySegment')\ndef read(segId):\n    lm = slicer.vtkOrientedImageData()\n    L.GetSegmentBinaryLabelmapRepresentation(seg, segId, lm)\n    return lm, ns.vtk_to_numpy(lm.GetPointData().GetScalars()).reshape(lm.GetDimensions()[::-1]) > 0\nlm, mask = read(sid)\nsp = lm.GetSpacing()[::-1]\nr = 3.0\nresult = ndimage.distance_transform_edt(np.pad(mask, 1), sampling=sp)[1:-1, 1:-1, 1:-1] > r\nout = slicer.vtkOrientedImageData()\nout.DeepCopy(lm)\nout.GetPointData().SetScalars(ns.numpy_to_vtk(result.astype(np.uint8).ravel(), deep=True, array_type=vtk.VTK_UNSIGNED_CHAR))\nold = s.GetSegmentIdBySegmentName('MyNewSegment')\nif old:\n    s.RemoveSegment(old)\ntarget = s.AddEmptySegment('', 'MyNewSegment', [0.0, 0.5, 1.0])\ns.SeparateSegmentLabelmap(target)\nL.SetBinaryLabelmapToSegment(out, seg, target, L.MODE_REPLACE)\n_, back = read(target)\n_, orig = read(sid)\nprint(int(mask.sum()), int(orig.sum()), int(result.sum()), int(back.sum()))\nprint([s.GetNthSegment(i).GetName() for i in range(s.GetNumberOfSegments())])\nprint([n.GetName() for n in slicer.util.getNodesByClass('vtkMRMLSegmentationNode')])\n```\n\nRead the printout before replying:\n\n- The 3rd and 4th numbers must be equal.\n- If the original must stay unchanged, the 1st and 2nd numbers must be equal.\n- The segment names must be the ones the user asked for.\n- Exactly one node must have the requested name.\n\nIf an earlier run wrote into the original segment, call `slicer.mrmlScene.RemoveNode(seg)` and rerun this script, which loads the file again. Then reply.\n\nThese do NOT exist: `vtk.vtkOrientedImageData`, `segNode.GetReferenceVolumeNode()`, `segment.GetData()`, `slicer.util.getSegmentBinaryLabelmapRepresentation`."
  }
]
