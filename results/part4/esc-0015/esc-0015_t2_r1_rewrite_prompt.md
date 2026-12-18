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
      "esc-0015"
    ],
    "description": "Use when the user wants to clean up or change a segment's voxels: remove small islands (connected components) below a size, keep only the largest component, split islands into segments, or smooth a mask, in place or into a new segment",
    "body": "For connected components, let the Segment Editor `Islands` effect do the edit. Use numpy only for smoothing or for writing into a new segment. Both work without a reference volume.\n\nCopy this whole script, change the names, path and edit settings, and run it once. It loads the file only if the node is missing, so it is safe to rerun.\n\n```python\nimport numpy as np\nfrom scipy import ndimage\nfrom vtk.util import numpy_support as ns\nfound = [n for n in slicer.util.getNodesByClass('vtkMRMLSegmentationNode') if n.GetName() == 'MySegmentation']\nseg = found[0] if found else slicer.util.loadSegmentation(path)\nseg.SetName('MySegmentation')\ns = seg.GetSegmentation()\nsid = s.GetSegmentIdBySegmentName('MySegment')\n\ndef read(segId):\n    g = s.GetSegment(segId)\n    lm = g.GetRepresentation('Binary labelmap')\n    a = ns.vtk_to_numpy(lm.GetPointData().GetScalars()).reshape(lm.GetDimensions()[::-1])\n    return lm, a == g.GetLabelValue()\n\ndef sizes(mask):\n    return np.bincount(ndimage.label(mask)[0].ravel())[1:].tolist()\n\nprint('before', sizes(read(sid)[1]))\n# --- edit part ---\nw = slicer.qMRMLSegmentEditorWidget()\nw.setMRMLScene(slicer.mrmlScene)\nen = slicer.mrmlScene.AddNewNodeByClass('vtkMRMLSegmentEditorNode')\nen.SetOverwriteMode(en.OverwriteNone)\nw.setMRMLSegmentEditorNode(en)\nw.setSegmentationNode(seg)\nen.SetSelectedSegmentID(sid)\nw.setActiveEffectByName('Islands')\ne = w.activeEffect()\ne.setParameter('Operation', 'REMOVE_SMALL_ISLANDS')\ne.setParameter('MinimumSize', '24')\ne.self().onApply()\nw.setActiveEffect(None)\nw = None\nslicer.mrmlScene.RemoveNode(en)\n# --- end of edit part ---\nprint('after', sizes(read(sid)[1]))\nprint(seg.GetName(), [s.GetNthSegment(i).GetName() for i in range(s.GetNumberOfSegments())])\n```\n\n**Choose the `Operation` that fits the request:**\n- `REMOVE_SMALL_ISLANDS`: keeps **every** component with at least `MinimumSize` voxels. Use it whenever the user gives a size limit. If components exactly at the limit should go too, add one to the limit.\n- `KEEP_LARGEST_ISLAND`: keeps one component. Use it only when the user asks for the largest. Set `MinimumSize` to `'1'`.\n- `SPLIT_ISLANDS_TO_SEGMENTS`: makes one segment per component of at least `MinimumSize` voxels.\n\nParameter values are strings.\n\n**Smoothing, or a result in a new segment:** replace the edit part with this.\n\n```python\nL = slicer.vtkSlicerSegmentationsModuleLogic\nlm, mask = read(sid)\n# smoothing: standard deviation in mm divided by spacing in z, y, x order\nresult = ndimage.gaussian_filter(mask.astype(float), [1.5 / sp for sp in lm.GetSpacing()[::-1]]) >= 0.5\n# components instead:\n# lab = ndimage.label(mask)[0]\n# c = np.bincount(lab.ravel())\n# c[0] = 0\n# result = (c >= 24)[lab]      # size limit\n# result = lab == c.argmax()   # largest only\nout = slicer.vtkOrientedImageData()\nout.DeepCopy(lm)\nout.GetPointData().SetScalars(ns.numpy_to_vtk(result.astype(np.uint8).ravel(), deep=True))\ntarget = sid   # new segment: target = s.AddEmptySegment('', 'MyNewSegment', [0.0, 0.5, 1.0])\nL.SetBinaryLabelmapToSegment(out, seg, target, L.MODE_REPLACE)\nprint('result', int(result.sum()), int(read(target)[1].sum()))\n```\n\nThe class is `slicer.vtkOrientedImageData`. `vtk.vtkOrientedImageData` does NOT exist, and neither does any import of it from `vtkmodules`. Without a reference volume, `slicer.util.arrayFromSegmentBinaryLabelmap` fails with 'No reference volume is found'. Don't add a new segment unless the user asks for one.\n\n**Before replying,** compare the printed sizes. After removing small islands, the `after` list must hold every `before` size that meets the limit and no others. If only one is left but several met the limit, the wrong operation was used. After keeping the largest, exactly one size remains. Once the printout is right, stop calling tools and report those numbers."
  }
]
